from logging import Logger
from typing import Any
import os
import psutil
import dolphin_memory_engine as dme
import asyncio
from .memory_addresses_pal import AddrInfo, AddrType
from .MSMFunctions import get_address

GAME_VERSION: str | None = None

# Process names used by the common Dolphin builds and forks. Store names
# without the optional Windows .exe suffix so one list works on every OS.
STANDARD_DOLPHIN_PROCESS_NAMES = frozenset({
    "dolphin",
    "dolphinqt2",
    "dolphin-emu",
    "dolphin-emu-qt2",
    "dolphin-emu-wx",
})

FORK_DOLPHIN_PROCESS_NAMES = frozenset({
    "slippi dolphin",
    "slippi-dolphin",
    "slippi_dolphin",
    "dolphinmpn",
    "dolphin mpn",
    "dolphin-mpn",
    "primehack",
    "ishiiruka",
})

SUPPORTED_DOLPHIN_PROCESS_NAMES = STANDARD_DOLPHIN_PROCESS_NAMES | FORK_DOLPHIN_PROCESS_NAMES

class DolphinException(Exception):
    pass

class DolphinClient:
    def __init__(self, logger: Logger):
        self.dme = dme
        self.logger = logger
        self.attempt = 1
        self.told_region = False
        self.told_fork_warning = False
        self.told_initialise_memory = False
        # Region-adjusted base addresses (the result of get_address on an AddrInfo's raw int). Pointer chains are
        # NOT cached here because where they point to changes between matches/modules.
        self.resolved_addrs: dict[int, int] = {}

    @staticmethod
    def get_running_dolphin_processes() -> list[str]:
        running = []
        for proc in psutil.process_iter(['name', 'exe', 'cmdline']):
            try:
                candidates = {proc.info['name']}
                if proc.info.get('exe'):
                    candidates.add(os.path.basename(proc.info['exe']))
                cmdline = proc.info.get('cmdline') or []
                if cmdline:
                    candidates.add(os.path.basename(cmdline[0]))

                for name in filter(None, candidates):
                    normalised = name.casefold().removesuffix(".exe")
                    if normalised in SUPPORTED_DOLPHIN_PROCESS_NAMES:
                        running.append(name)
                        break
            except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                continue
        return running

    @classmethod
    def check_for_dolphin(cls):
        dolphin_count = len(cls.get_running_dolphin_processes())

        if dolphin_count > 1:
            return 2
        elif dolphin_count == 1:
            return 1
        else:
            return 0

    async def attempt_to_hook(self):
        fork_processes = [
            process_name
            for process_name in self.get_running_dolphin_processes()
            if process_name.casefold().removesuffix(".exe") in FORK_DOLPHIN_PROCESS_NAMES
        ]
        if fork_processes and not self.told_fork_warning:
            self.logger.warning(
                "Detected Dolphin fork: %s. Mario Sports Mix is developed and tested with standard Dolphin, "
                "memory addresses or client behaviour may not work correctly. Please report back if things work or don't.",
                ", ".join(fork_processes),
            )
            self.told_fork_warning = True

        if not self.dme.is_hooked():
            self.logger.info(f"Attempting to hook: Attempt {self.attempt}")
            self.dme.hook()

        if self.dme.is_hooked():
            self.logger.info("Hooked successfully!")
            self.attempt = 1  # Reset counter on success
        else:
            dolphin_status = self.check_for_dolphin()

            if dolphin_status == 0:
                self.logger.info("Failed to hook! Dolphin isn't running!")
            elif dolphin_status == 1:
                self.logger.info("Failed to hook! Mario Sports Mix isn't running!")
            elif dolphin_status == 2:
                self.logger.info("Failed to hook! Too many Dolphin instances are running!")

            self.attempt += 1
            await asyncio.sleep(5)

    def check_region(self):
        global GAME_VERSION

        try:
            byte = self.dme.read_bytes(0x80000000, 6)
            decoded = byte.decode("utf-8", errors="ignore")
        except RuntimeError:
            if not self.told_initialise_memory:
                self.logger.info("Waiting for memory to initialise...")
                self.told_initialise_memory = True
            return False

        if decoded == "RMKP01":
            detected_version = "PAL"
        elif decoded == "RMKE01":
            detected_version = "NTSC-U"
        else:
            GAME_VERSION = None
            self.told_region = False
            self.logger.info(f"Unsupported or unreadable game ID: {decoded!r}")
            return False

        if GAME_VERSION != detected_version:
            self.told_region = False
            # Cached base addresses depend on the region
            self.resolved_addrs.clear()

        GAME_VERSION = detected_version
        if not self.told_region:
            self.logger.info(f"{detected_version} Detected!")
            self.told_region = True
            self.told_initialise_memory = False

        return True

    def is_hooked(self):
        if self.dme.is_hooked():
            return True
        else:
            return False

    def _assert_hooked(self):
        if not self.dme.is_hooked():
            raise DolphinException("Not hooked to Dolphin")

    def disconnect(self):
        global GAME_VERSION

        if self.dme.is_hooked():
            self.dme.un_hook()
        GAME_VERSION = None
        self.told_region = False
        self.told_fork_warning = False
        self.resolved_addrs.clear()

    def _resolve_addr(self, address: AddrInfo) -> int:
        """Resolves an AddrInfo into a real Dolphin memory address.

        An AddrInfo's addr is either a raw int or another AddrInfo (a chain). Only the innermost raw int goes through
        get_address (region adjustment), unless that AddrInfo has adjust_region=False. After that each AddrInfo, from the innermost to the outermost, follows its
        own pointers (if it has any) from the address so far."""

        self._assert_hooked()

        chain: list[AddrInfo] = []
        curr: AddrInfo | int = address

        while isinstance(curr, AddrInfo):
            chain.append(curr)
            curr = curr.addr

        # The innermost AddrInfo holds the raw int, so its adjust_region decides whether get_address is used
        adjust_region = chain[-1].adjust_region

        if not isinstance(curr, int):
            raise TypeError(f"Expected int or AddrInfo for addr, got {type(curr).__name__}")

        if adjust_region:
            addr = get_address(curr)
        else:
            addr = curr

        # Pointers are dynamic, they must be followed every time
        for node in reversed(chain):
            if node.pointers:
                addr = self.dme.follow_pointers(addr, list(node.pointers))

        return addr

    def resolve(self, address: AddrInfo) -> int:
        """Public version of _resolve_addr. Raises RuntimeError if a pointer in the chain can't be followed,
        which is useful for checking whether pointers are valid yet."""
        return self._resolve_addr(address)

    def read_bytes(self, address: int, size: int) -> bytes:
        """Reads raw bytes from an absolute (already resolved) address"""
        self._assert_hooked()
        return self.dme.read_bytes(address, size)

    def write_bytes(self, address: int, data: bytes):
        """Writes raw bytes to an absolute (already resolved) address"""
        self._assert_hooked()
        self.dme.write_bytes(address, data)

    def read(self, address: AddrInfo) -> Any:
        self._assert_hooked()

        addr = self._resolve_addr(address)

        match address.type:
            case AddrType.BYTE:
                return self.dme.read_byte(addr)
            case AddrType.HALFWORD:
                return int.from_bytes(self.dme.read_bytes(addr, 2), "big")
            case AddrType.WORD:
                return self.dme.read_word(addr)
            case AddrType.FLOAT:
                return self.dme.read_float(addr)
            case AddrType.STRING:
                raw = self.dme.read_bytes(addr, address.string_length)
                return raw.decode("utf-8", errors="ignore").split('\x00')[0]
            case _:
                raise ValueError(f"AddrInfo.type={address.type} doesn't exist inside the class!")

    def write(self, address: AddrInfo, value: Any):
        self._assert_hooked()

        addr = self._resolve_addr(address)

        match address.type:
            case AddrType.BYTE:
                self.dme.write_byte(addr, int(value))
            case AddrType.HALFWORD:
                self.dme.write_bytes(addr, int(value).to_bytes(2, "big"))
            case AddrType.WORD:
                self.dme.write_word(addr, int(value))
            case AddrType.FLOAT:
                self.dme.write_float(addr, float(value))
            case AddrType.STRING:
                data = value.encode("utf-8")
                if address.length is not None and len(data) > address.length:
                    raise ValueError(f"{value!r} is longer than the {address.length} bytes reserved for this address")
                self.dme.write_bytes(addr, data.ljust(address.string_length, b'\x00'))
            case _:
                raise ValueError(f"AddrInfo.type={address.type} doesn't exist inside the class!")