from __future__ import annotations
from dataclasses import dataclass
from enum import Enum

class AddrType(Enum):
    """This dictates how an address should be read/wrote to by the read/write functions"""

    BYTE = 1
    HALFWORD = 2
    WORD = 3
    FLOAT = 4
    STRING = 5

DEFAULT_STRING_LENGTH = 5


@dataclass(frozen=True)
class AddrInfo:
    addr: int | AddrInfo
    type: AddrType
    pointers: tuple[int, ...] | None = None
    length: int | None = None  # STRING only: bytes to read. None = DEFAULT_STRING_LENGTH
    adjust_region: bool = True  # False = use addr exactly as written, skipping get_address (region offset)

    def __post_init__(self):
        if self.length is not None:
            if self.type is not AddrType.STRING:
                raise ValueError("length can only be set on STRING addresses")
            if self.length < 1:
                raise ValueError("length must be at least 1")

    def __str__(self) -> str:
        pointer_text = f" (Pointers={','.join([str(ptr) for ptr in self.pointers])})" if self.pointers else ""
        length_text = f" (Length={self.string_length})" if self.type == AddrType.STRING else ""
        region_text = "" if self.adjust_region else " (No region adjustment)"
        return f"{self.addr} with type {self.type}{length_text}{pointer_text}{region_text}"

    @property
    def string_length(self) -> int:
        """How many bytes a string read should use for this address."""
        return DEFAULT_STRING_LENGTH if self.length is None else self.length

# Pointers are usually the same for PAL & NTSC-U
class Pointers:
    class Match:
        current_module_offsets = (0x1F5,)
        set_break_offsets = (0x94,)

        d_ball_held_by = (0x24, 0x214, 0x28C)
        b_ball_held_by = (0x18, 0x214, 0x178)


    class PartyMode:
        hh_current_score = (0x27C,)
        hh_goal_score = (0x294,)
        hh_perfection = (0x2B4,)  # 1 = Perfect, 0 = Flawed

    class VBP:  # Various Ball Pointers
        item_ball = (0x18, 0x2D)  # B+H+V: 0 = Regular, 1 = Item | D: 1= Regular, 2 = Item
        v_last_held_offsets = (0x24, 0x214, 0x134)

    class Player:
        special_meter_offsets = (0x10, 0x10C)
        special_active_offsets = (0xE0, 0x154)

        class B1:
            dodge_damage = (0x1F4,)
            is_cpu = (0x54, 0x0, 0x6F)
            bod_dodge_damage = (0x1B4,)
            ss_score = (0x2D4,)
            hh_balls_received = (0x26C,)

            class Position:
                x_offsets = (0x54, 0x0, 0x90, 0x98)
                y_offsets = (0x54, 0x0, 0x90, 0x9C)
                z_offsets = (0x54, 0x0, 0x90, 0xA0)
                rotation_offsets = (0x54, 0x0, 0x90, 0xB4)

        class B2:
            dodge_damage = (0x1FC,)
            is_cpu = (0x54, 0x8, 0x6F)

            class Position:
                x_offsets = (0x54, 0x8, 0x90, 0x98)
                y_offsets = (0x54, 0x8, 0x90, 0x9C)
                z_offsets = (0x54, 0x8, 0x90, 0xA0)
                rotation_offsets = (0x54, 0x8, 0x90, 0xB4)

        class B3:
            dodge_damage = (0x204,)
            is_cpu = (0x54, 0x10, 0x6F)

            class Position:
                x_offsets = (0x54, 0x10, 0x90, 0x98)
                y_offsets = (0x54, 0x10, 0x90, 0x9C)
                z_offsets = (0x54, 0x10, 0x90, 0xA0)
                rotation_offsets = (0x54, 0x10, 0x90, 0xB4)

        class QuestionPanel:
            item_prob_table = 0x38
            ITEM_OFFSETS = (0x00, 0x04, 0x08, 0x0C, 0x10, 0x14, 0x18)

            TABLE_BASES = {
                "primary_1": 0x9A4,
                "primary_2": 0x9E4,
                "secondary_1": 0xAE4,
                "secondary_2": 0xB24,
            }

    class Opponent:
        class R1:  # This is P2 in party mode
            bod_dodge_damage = (0x1B8,)
            ss_score = (0x2D8,)
            hh_balls_received = (0x270,)

        class R2:  # This is P3 in party mode
            bod_dodge_damage = (0x1BC,)
            ss_score = (0x2DC,)
            hh_balls_received = (0x274,)

        class R3:  # This is P4 in party mode
            bod_dodge_damage = (0x1C0,)
            ss_score = (0x2E0,)
            hh_balls_received = (0x278,)

    class Volleyball:
        class ThrowTimeOffsets:
            b1 = (0x54, 0x0, 0x90, 0x1B4)

    class Boss:
        behemoth_hp_offsets = (0x34, 0x1F0)
        max_hp_offsets = (0x20, 0x34, 0x1F4)


class MusicFiles:
    class MenuSongs:
        base_addr = 0x80DC76CF
        offset = 0x38

        title_theme = AddrInfo(base_addr, AddrType.STRING, length=17)
        exhibition_settings = AddrInfo(base_addr + offset, AddrType.STRING, length=17)
        wifi_menu = AddrInfo(base_addr + offset * 2, AddrType.STRING, length=17)
        records_menu = AddrInfo(base_addr + offset * 3, AddrType.STRING, length=17)

    class StageSongs:
        base_addr = 0x80DC77AF
        offset = 0x3C

        mario_stadium = AddrInfo(base_addr, AddrType.STRING, length=18)
        mario_stadium_fast = AddrInfo(base_addr + offset, AddrType.STRING, length=19)
        koopa_troopa_beach = AddrInfo(base_addr + offset * 2, AddrType.STRING, length=18)
        koopa_troopa_beach_fast = AddrInfo(base_addr + offset * 3, AddrType.STRING, length=19)
        peachs_castle = AddrInfo(base_addr + offset * 4, AddrType.STRING, length=18)
        peachs_castle_fast = AddrInfo(base_addr + offset * 5, AddrType.STRING, length=19)
        toad_park = AddrInfo(base_addr + offset * 6, AddrType.STRING, length=18)
        toad_park_fast = AddrInfo(base_addr + offset * 7, AddrType.STRING, length=19)
        dk_dock = AddrInfo(base_addr + offset * 8, AddrType.STRING, length=18)
        dk_dock_fast = AddrInfo(base_addr + offset * 9, AddrType.STRING, length=19)
        luigis_mansion = AddrInfo(base_addr + offset * 10, AddrType.STRING, length=18)
        luigis_mansion_fast = AddrInfo(base_addr + offset * 11, AddrType.STRING, length=19)
        daisy_garden = AddrInfo(base_addr + offset * 12, AddrType.STRING, length=18)
        daisy_garden_fast = AddrInfo(base_addr + offset * 13, AddrType.STRING, length=19)
        wario_factory = AddrInfo(base_addr + offset * 14, AddrType.STRING, length=18)
        wario_factory_fast = AddrInfo(base_addr + offset * 15, AddrType.STRING, length=19)
        bowser_jr_blvd = AddrInfo(base_addr + offset * 16, AddrType.STRING, length=18)
        bowser_jr_blvd_fast = AddrInfo(base_addr + offset * 17, AddrType.STRING, length=19)
        bowsers_castle = AddrInfo(base_addr + offset * 18, AddrType.STRING, length=18)
        bowsers_castle_fast = AddrInfo(base_addr + offset * 19, AddrType.STRING, length=19)
        waluigi_pinball = AddrInfo(base_addr + offset * 20, AddrType.STRING, length=18)
        waluigi_pinball_fast = AddrInfo(base_addr + offset * 21, AddrType.STRING, length=19)
        ghoulish_galleon = AddrInfo(base_addr + offset * 22, AddrType.STRING, length=18)
        ghoulish_galleon_fast = AddrInfo(base_addr + offset * 23, AddrType.STRING, length=19)
        star_ship = AddrInfo(base_addr + offset * 24, AddrType.STRING, length=18)
        star_ship_fast = AddrInfo(base_addr + offset * 25, AddrType.STRING, length=19)
        western_junction = AddrInfo(base_addr + offset * 26, AddrType.STRING, length=18)
        western_junction_fast = AddrInfo(base_addr + offset * 27, AddrType.STRING, length=19)
        behemoth_stage = AddrInfo(base_addr + offset * 28, AddrType.STRING, length=18)
        behemoth_stage_fast = AddrInfo(base_addr + offset * 29, AddrType.STRING, length=19)

    class PartySongs:
        base_addr = 0x80DC7EFF
        offset = 0x3C

        smash_skate_normal = AddrInfo(base_addr, AddrType.STRING, length=18)
        smash_skate_normal_fast = AddrInfo(base_addr + offset, AddrType.STRING, length=19)
        feed_petey_normal = AddrInfo(base_addr + offset * 2, AddrType.STRING, length=18)
        feed_petey_bonus_time = AddrInfo(base_addr + offset * 3, AddrType.STRING, length=22)
        feed_petey_normal_fast = AddrInfo(base_addr + offset * 4 + 0x04, AddrType.STRING, length=19)
        bob_omb_dodge_normal = AddrInfo(base_addr + offset * 5 + 0x04, AddrType.STRING, length=18)
        bob_omb_dodge_normal_fast = AddrInfo(base_addr + offset * 6 + 0x04, AddrType.STRING, length=19)
        harmony_hustle_normal = AddrInfo(base_addr + offset * 7 + 0x04, AddrType.STRING, length=18)
        harmony_hustle_normal_fast = AddrInfo(base_addr + offset * 8 + 0x04, AddrType.STRING, length=19)
        smash_skate_hard = AddrInfo(base_addr + offset * 9 + 0x04, AddrType.STRING, length=18)
        smash_skate_hard_fast = AddrInfo(base_addr + offset * 10 + 0x04, AddrType.STRING, length=19)
        feed_petey_hard = AddrInfo(base_addr + offset * 11 + 0x04, AddrType.STRING, length=18)
        feed_petey_hard_fast = AddrInfo(base_addr + offset * 12 + 0x04, AddrType.STRING, length=19)
        bob_omb_dodge_hard = AddrInfo(base_addr + offset * 13 + 0x04, AddrType.STRING, length=18)
        bob_omb_dodge_hard_fast = AddrInfo(base_addr + offset * 14 + 0x04, AddrType.STRING, length=19)

    class TournamentSongs:
        base_addr = 0x80DC8287
        offset = 0x40

        tournament_opening = AddrInfo(base_addr, AddrType.STRING, length=23)
        mushroom_cup = AddrInfo(base_addr + offset, AddrType.STRING, length=23)
        flower_cup = AddrInfo(base_addr + offset * 2, AddrType.STRING, length=23)
        star_cup = AddrInfo(base_addr + offset * 3, AddrType.STRING, length=23)
        tournament_victory = AddrInfo(base_addr + offset * 4, AddrType.STRING, length=22)

    class MiscSongs:
        # Commented out to avoid potential infinite loops
        # win_1 = 0x80DC83C7 # String
        # lose_1 = 0x80DC83FF # String
        win_2 = AddrInfo(0x80DC8437, AddrType.STRING, length=16)
        lose_2 = AddrInfo(0x80DC846F, AddrType.STRING, length=17)
        matching = AddrInfo(0x80DC84A7, AddrType.STRING, length=18)
        results = AddrInfo(0x80DC84E3, AddrType.STRING, length=16)
        get_item = AddrInfo(0x80DC851B, AddrType.STRING, length=17)
        starman = AddrInfo(0x80DC8553, AddrType.STRING, length=17)
        star_road_complete = AddrInfo(0x80DC858B, AddrType.STRING, length=17)

    class HarmonyHustlePreviews:
        base_addr = 0x80DC8EC3
        offset = 0x44

        classic_ocean = AddrInfo(base_addr, AddrType.STRING, length=27)
        chocobo_rhythm = AddrInfo(base_addr + offset, AddrType.STRING, length=27)
        mario_athletic = AddrInfo(base_addr + offset * 2, AddrType.STRING, length=27)
        bloocheep_ocean = AddrInfo(base_addr + offset * 3, AddrType.STRING, length=27)
        chocobo_pop = AddrInfo(base_addr + offset * 4, AddrType.STRING, length=27)
        punk_athletic = AddrInfo(base_addr + offset * 5, AddrType.STRING, length=27)
        punk_ocean = AddrInfo(base_addr + offset * 6, AddrType.STRING, length=27)
        chocobo_beat = AddrInfo(base_addr + offset * 7, AddrType.STRING, length=27)
        island_athletic = AddrInfo(base_addr + offset * 8, AddrType.STRING, length=27)
        mushroom_mix_medley = AddrInfo(base_addr + offset * 9, AddrType.STRING, length=27)
        flower_mix_medley = AddrInfo(base_addr + offset * 10, AddrType.STRING, length=27)
        star_mix_medley = AddrInfo(base_addr + offset * 11, AddrType.STRING, length=27)


class MatchAddresses:
    game_code = AddrInfo(0x80000000, AddrType.STRING, length=6)
    match_status = AddrInfo(0x804D78BC, AddrType.BYTE)  # 0=Ongoing, 1=Win, 2=Lose, 3=Tie
    match_started = AddrInfo(0x805C1977, AddrType.BYTE)  # 1 = Yes, 0 = No
    current_court = AddrInfo(0x8047888E, AddrType.STRING)  # Uses -0xF20 for NTSC-U
    current_period = AddrInfo(0x804D77CC, AddrType.BYTE)  # Starts at 0
    max_periods = AddrInfo(0x804D77CB, AddrType.BYTE)  # Uses normal 1, 2, 3, 4 & 5
    current_module = AddrInfo(0x804D1154, AddrType.WORD, Pointers.Match.current_module_offsets)
    special_active = AddrInfo(0x804D0F98, AddrType.WORD, Pointers.Player.special_active_offsets)
    using_special = AddrInfo(0x805C0CC8, AddrType.WORD)
    tournament_diff = AddrInfo(0x804D5FB8, AddrType.BYTE)  # Mushroom Cup uses one less (0 for Normal, 1 for Hard)
    exhibition_diff = AddrInfo(0x804D77D3, AddrType.BYTE) 
    ex_diff_on_menu = AddrInfo(0x80B3B16C, AddrType.WORD)  # 0 = Easy, etc
    paused = AddrInfo(0x804D069B, AddrType.BYTE) 
    cutscene_active = AddrInfo(0x805C1999, AddrType.BYTE) 
    loading_screen_active = AddrInfo(0x804D8354, AddrType.WORD) 
    set_break = AddrInfo(0x804D1178, AddrType.WORD, Pointers.Match.set_break_offsets)
    game_speed = AddrInfo(0x804D77F4, AddrType.FLOAT)
    stage_tint = AddrInfo(0x805C1C64, AddrType.WORD)  # In RGBA format, though Alpha Channel is unnused.

    shot_clock = AddrInfo(0x804D77F0, AddrType.FLOAT)
    time_remaining = AddrInfo(0x804D77E4, AddrType.FLOAT) 
    max_time = AddrInfo(0x804D77E0, AddrType.FLOAT) 

    # Opposing Team Characters
    red_character_1 = AddrInfo(0x804D7809, AddrType.BYTE)
    red_character_2 = AddrInfo(0x804D780B, AddrType.BYTE)
    red_character_3 = AddrInfo(0x804D780D, AddrType.BYTE)
    red_character_4 = AddrInfo(0x804D780F, AddrType.BYTE)

    current_sport = AddrInfo(0x804D77C4, AddrType.BYTE)  # 0 = Basketball, 1 = Volleyball, 2 = Dodgeball, 3 = Hockey
    is_party_mode = AddrInfo(0x804D77C5, AddrType.BYTE)  # 0 = Regular Sport, 2 = Party Mode

    # 4 = 2v2, 0 = 3v3
    game_layout = AddrInfo(0x804D77C6, AddrType.BYTE)

    d_ball_held_by = AddrInfo(0x804d0f74, AddrType.WORD, Pointers.Match.d_ball_held_by)
    b_ball_held_by = AddrInfo(0x804d0f74, AddrType.WORD, Pointers.Match.b_ball_held_by)

    pal_prob_tables_using = AddrInfo(0x8012E938, AddrType.WORD, adjust_region=False)
    ntscu_prob_tables_using = AddrInfo(0x8012E8B4, AddrType.WORD, adjust_region=False)


# noinspection unsupported-operator
class TournamentAddresses:
    player_current_node = AddrInfo(0x804D5D1F, AddrType.BYTE)
    player_character = AddrInfo(0x804D5D18, AddrType.BYTE)
    player_teammate_1 = AddrInfo(0x804D5D19, AddrType.BYTE)
    player_teammate_2 = AddrInfo(0x804D5D1A, AddrType.BYTE)

    current_tournament_sport_variation = AddrInfo(0x804D7094, AddrType.BYTE)  # 0 = Basketball, 1 = Volleyball, 2 = Dodgeball, 3 = Hockey, 5 = Sports Mix
    current_tournament_cup = AddrInfo(0x804D7095, AddrType.BYTE) 
    current_tournament_map = AddrInfo(0x804D7096, AddrType.BYTE)
    current_tournament_song = AddrInfo(0x804D7097, AddrType.BYTE)
    current_tournament_round = AddrInfo(0x804D70A3, AddrType.BYTE) 

    round_1_match_1_stage = AddrInfo(0x804D5F5A, AddrType.BYTE)
    round_1_match_2_stage = AddrInfo(0x804D5F6A, AddrType.BYTE)
    round_1_match_3_stage = AddrInfo(0x804D5F7A, AddrType.BYTE)
    round_1_match_4_stage = AddrInfo(0x804D5F8A, AddrType.BYTE)
    round_2_match_1_stage = AddrInfo(0x804D5F9A, AddrType.BYTE)
    round_2_match_2_stage = AddrInfo(0x804D5FAA, AddrType.BYTE)
    round_3_match_1_stage = AddrInfo(0x804D5FBA, AddrType.BYTE)
    node_17_stage = AddrInfo(0x804D5FCA, AddrType.BYTE)
    alt_path_stage = AddrInfo(0x804D5FDA, AddrType.BYTE)

    round_1_match_1_mode = AddrInfo(0x804D5F56, AddrType.BYTE)
    round_1_match_2_mode = AddrInfo(0x804D5F66, AddrType.BYTE)
    round_1_match_3_mode = AddrInfo(0x804D5F76, AddrType.BYTE)
    round_1_match_4_mode = AddrInfo(0x804D5F86, AddrType.BYTE)
    round_2_match_1_mode = AddrInfo(0x804D5F96, AddrType.BYTE)
    round_2_match_2_mode = AddrInfo(0x804D5FA6, AddrType.BYTE)
    round_3_match_1_mode = AddrInfo(0x804D5FB6, AddrType.BYTE)
    node_17_mode = AddrInfo(0x804D5FC6, AddrType.BYTE)
    alt_path_mode = AddrInfo(0x804D5FD6, AddrType.BYTE)

    alt_path_condition_fufilled = AddrInfo(0x804D6FBC, AddrType.BYTE)  # Also checks for winning Alt Path missions


    # Alt path unlocks for the *current* tournament (the per-sport copies live in each sport's Tournament class)
    mushroom_alt_paths_unlocked = AddrInfo(0x804D6FFD, AddrType.BYTE)  # Bit 0 = Normal | Bit 1 = Hard
    flower_alt_paths_unlocked = AddrInfo(0x804D701D, AddrType.BYTE) 
    star_alt_paths_unlocked = AddrInfo(0x804D703D, AddrType.BYTE)  # Also controls Final Fantasy Character Spawns

    flower_inner_bridges_toggle = AddrInfo(0x804D701E, AddrType.BYTE) 
    flower_outer_bridges_toggle = AddrInfo(0x804D701F, AddrType.BYTE) 

    # +0x24 offset between players
    cpu_1_current_node = AddrInfo(player_current_node.addr + 0x24, AddrType.BYTE)
    cpu_2_current_node = AddrInfo(player_current_node.addr + 0x48, AddrType.BYTE)
    cpu_3_current_node = AddrInfo(player_current_node.addr + 0x6C, AddrType.BYTE)
    cpu_4_current_node = AddrInfo(player_current_node.addr + 0x90, AddrType.BYTE)
    cpu_5_current_node = AddrInfo(player_current_node.addr + 0xB4, AddrType.BYTE)
    cpu_6_current_node = AddrInfo(player_current_node.addr + 0xD8, AddrType.BYTE)
    cpu_7_current_node = AddrInfo(player_current_node.addr + 0xFC, AddrType.BYTE)

    cpu_1_character = AddrInfo(player_character.addr + 0x24, AddrType.BYTE)
    cpu_1_teammate_1 = AddrInfo(player_teammate_1.addr + 0x24, AddrType.BYTE)
    cpu_1_teammate_2 = AddrInfo(player_teammate_2.addr + 0x24, AddrType.BYTE)

    cpu_2_character = AddrInfo(player_character.addr + 0x48, AddrType.BYTE)
    cpu_2_teammate_1 = AddrInfo(player_teammate_1.addr + 0x48, AddrType.BYTE)
    cpu_2_teammate_2 = AddrInfo(player_teammate_2.addr + 0x48, AddrType.BYTE)

    cpu_3_character = AddrInfo(player_character.addr + 0x6C, AddrType.BYTE)
    cpu_3_teammate_1 = AddrInfo(player_teammate_1.addr + 0x6C, AddrType.BYTE)
    cpu_3_teammate_2 = AddrInfo(player_teammate_2.addr + 0x6C, AddrType.BYTE)

    cpu_4_character = AddrInfo(player_character.addr + 0x90, AddrType.BYTE)
    cpu_4_teammate_1 = AddrInfo(player_teammate_1.addr + 0x90, AddrType.BYTE)
    cpu_4_teammate_2 = AddrInfo(player_teammate_2.addr + 0x90, AddrType.BYTE)

    cpu_5_character = AddrInfo(player_character.addr + 0xB4, AddrType.BYTE)
    cpu_5_teammate_1 = AddrInfo(player_teammate_1.addr + 0xB4, AddrType.BYTE)
    cpu_5_teammate_2 = AddrInfo(player_teammate_2.addr + 0xB4, AddrType.BYTE)

    cpu_6_character = AddrInfo(player_character.addr + 0xD8, AddrType.BYTE)
    cpu_6_teammate_1 = AddrInfo(player_teammate_1.addr + 0xD8, AddrType.BYTE)
    cpu_6_teammate_2 = AddrInfo(player_teammate_2.addr + 0xD8, AddrType.BYTE)

    cpu_7_character = AddrInfo(player_character.addr + 0xFC, AddrType.BYTE)
    cpu_7_teammate_1 = AddrInfo(player_teammate_1.addr + 0xFC, AddrType.BYTE)
    cpu_7_teammate_2 = AddrInfo(player_teammate_2.addr + 0xFC, AddrType.BYTE)

    ff_team_character_1 = AddrInfo(0x804D7809, AddrType.BYTE)
    ff_team_character_2 = AddrInfo(0x804D780B, AddrType.BYTE)
    ff_team_character_3 = AddrInfo(0x804D780D, AddrType.BYTE)

class PartyMode:
    difficulty = AddrInfo(0x804D7978, AddrType.WORD)  # Also used for HH stage

    class FeedPetey:
        difficulty = AddrInfo(0x804D99DC, AddrType.WORD)

        class Tabs:
            tabs = AddrInfo(0x90226D74, AddrType.BYTE)
            apple_tab = AddrInfo(0x90226D75, AddrType.BYTE)
            watermelon_tab = AddrInfo(0x90226D76, AddrType.BYTE)

    class HarmonyHustle:
        stage = AddrInfo(0x804D7978, AddrType.WORD)  # Used for PM difficulty
        started = AddrInfo(0x80925F48, AddrType.BYTE)  # 1 = Started (read with read_byte in MSMContext)

        class Tabs:
            tabs = AddrInfo(0x90226D68, AddrType.BYTE)
            one_note_tab = AddrInfo(0x90226D69, AddrType.BYTE)
            two_note_tab = AddrInfo(0x90226D6A, AddrType.BYTE)
            three_note_tab = AddrInfo(0x90226D6B, AddrType.BYTE)

    class BobOmbDodge:
        difficulty = AddrInfo(0x804D99FC, AddrType.WORD)

        class Tabs:
            tabs = AddrInfo(0x90226D8C, AddrType.BYTE)
            bob_omb_tab = AddrInfo(0x90226D8D, AddrType.BYTE)
            cannon_tab = AddrInfo(0x90226D8E, AddrType.BYTE)

    class SmashSkate:
        difficulty = AddrInfo(0x804D9A0C, AddrType.WORD)

        class Tabs:
            tabs = AddrInfo(0x90226D80, AddrType.BYTE)
            hockey_stick_tab = AddrInfo(0x90226D81, AddrType.BYTE)
            skate_tab = AddrInfo(0x90226D82, AddrType.BYTE)


class CupsWonMultiple:
    # All are halfwords (2 bytes)
    # These do like nothing, they're just the record book stuff
    class Basketball:
        mushroom_cup = AddrInfo(0x902299B0, AddrType.HALFWORD)
        flower_cup = AddrInfo(0x902299B2, AddrType.HALFWORD)
        star_cup = AddrInfo(0x902299B4, AddrType.HALFWORD)

    class Dodgeball:
        mushroom_cup = AddrInfo(0x90229A38, AddrType.HALFWORD)
        flower_cup = AddrInfo(0x90229A3A, AddrType.HALFWORD)
        star_cup = AddrInfo(0x90229A3C, AddrType.HALFWORD)

    class Volleyball:
        mushroom_cup = AddrInfo(0x902299F4, AddrType.HALFWORD)
        flower_cup = AddrInfo(0x902299F6, AddrType.HALFWORD)
        star_cup = AddrInfo(0x902299F8, AddrType.HALFWORD)

    class Hockey:
        mushroom_cup = AddrInfo(0x90229A7C, AddrType.HALFWORD)
        flower_cup = AddrInfo(0x90229A7E, AddrType.HALFWORD)
        star_cup = AddrInfo(0x90229A80, AddrType.HALFWORD)


class WonStarCups:
    # All are byte
    # 0 = None, 1 = Beat Normal, 2 = Beat Hard
    # These are apparently tied to Behemoth unlocking
    basketball = AddrInfo(0x90227525, AddrType.BYTE)
    volleyball = AddrInfo(0x90227D25, AddrType.BYTE)
    dodgeball = AddrInfo(0x90228525, AddrType.BYTE)
    hockey = AddrInfo(0x90228D25, AddrType.BYTE)


class TutorialPlayed:
    # All byte
    # 0 = None, 1 = Watched Basic, 2 = Watched Hard
    basketball = AddrInfo(0x90226E54, AddrType.BYTE)
    volleyball = AddrInfo(0x90226E64, AddrType.BYTE)
    dodgeball = AddrInfo(0x90226E74, AddrType.BYTE)
    hockey = AddrInfo(0x90226E84, AddrType.BYTE)


class GamesPlayed:
    basketball = AddrInfo(0x902299AC, AddrType.WORD)
    dodgeball = AddrInfo(0x90229A34, AddrType.WORD)
    volleyball = AddrInfo(0x902299F0, AddrType.WORD)
    hockey = AddrInfo(0x90229A78, AddrType.WORD)


class PlayerAddresses:
    item_held = AddrInfo(0x804D789C, AddrType.WORD) 
    various_ball_pointers = AddrInfo(0x804D0F98, AddrType.WORD)  # Has Pointers (several chains: Pointers.VBP)
    human_players = AddrInfo(0x804D8E14, AddrType.BYTE)  # Is 0 in demo

    special_meter = AddrInfo(0x804D0F8C, AddrType.FLOAT, Pointers.Player.special_meter_offsets)

    # Characters and costumes
    character_1 = AddrInfo(0x804D7808, AddrType.BYTE)
    character_2 = AddrInfo(0x804D780A, AddrType.BYTE)
    character_3 = AddrInfo(0x804D780C, AddrType.BYTE)

    costume_1 = AddrInfo(0x804D7810, AddrType.BYTE)
    costume_2 = AddrInfo(0x804D7812, AddrType.BYTE)
    costume_3 = AddrInfo(0x804D7814, AddrType.BYTE)

    various_shp_pointers = AddrInfo(0x805C1C70, AddrType.WORD)  # Various Score/HP Pointers | Has Pointers (several chains: Pointers.Player/Opponent/PartyMode)
    dodge_max_health = AddrInfo(0x804D78D0, AddrType.WORD)

    b1_cpu = AddrInfo(0x805C1B50, AddrType.BYTE, Pointers.Player.B1.is_cpu)
    b2_cpu = AddrInfo(0x805C1B50, AddrType.BYTE, Pointers.Player.B2.is_cpu)
    b3_cpu = AddrInfo(0x805C1B50, AddrType.BYTE, Pointers.Player.B3.is_cpu)

    # Score and coins
    class Score:
        coins = AddrInfo(0x804D785C, AddrType.WORD) 
        score_period_1 = AddrInfo(0x804D7E18, AddrType.WORD)
        score_period_2 = AddrInfo(0x804D7E1C, AddrType.WORD)
        score_period_3 = AddrInfo(0x804D7E20, AddrType.WORD)
        score_period_4 = AddrInfo(0x804D7E24, AddrType.WORD)
        score_period_5 = AddrInfo(0x804D7E28, AddrType.WORD)
        feed_petey_score = AddrInfo(0x804D7DF8, AddrType.WORD)

    class Position:
        pos = AddrInfo(0x805C1B50, AddrType.FLOAT)  # Has Pointers (x/y/z/rotation chains per player: Pointers.Player.B*.Position)

    class QuestionPanel:
        item_prob_table = 0x805C1BA0

        tables: dict[str, list[AddrInfo]] = {
            name: [
                AddrInfo(
                    item_prob_table,
                    AddrType.WORD,
                    (Pointers.Player.QuestionPanel.item_prob_table, base + offset),
                )
                for offset in Pointers.Player.QuestionPanel.ITEM_OFFSETS
            ]
            for name, base in Pointers.Player.QuestionPanel.TABLE_BASES.items()
        }


class OpponentAddresses:
    item_held = AddrInfo(0x804D78A0, AddrType.WORD) 
    dodge_max_health = AddrInfo(0x804D78D4, AddrType.WORD)

    # Score and coins
    class Score:
        coins = AddrInfo(0x804D7860, AddrType.WORD) 
        score_period_1 = AddrInfo(0x804D7E2C, AddrType.WORD)
        score_period_2 = AddrInfo(0x804D7E30, AddrType.WORD)
        score_period_3 = AddrInfo(0x804D7E34, AddrType.WORD)
        score_period_4 = AddrInfo(0x804D7E38, AddrType.WORD)
        score_period_5 = AddrInfo(0x804D7E3C, AddrType.WORD)
        r1_fp_score = AddrInfo(0x804D7DFC, AddrType.WORD)
        r2_fp_score = AddrInfo(0x804D7E00, AddrType.WORD)
        r3_fp_score = AddrInfo(0x804D7E04, AddrType.WORD)


class BasketballAddresses:
    time = AddrInfo(0x804D9977, AddrType.BYTE) 

    class Tournament:
        tabs = AddrInfo(0x90226D98, AddrType.BYTE)  # 2 = Normal, 3 = Normal + Hard
        normal_cups = AddrInfo(0x90226D99, AddrType.BYTE)
        hard_cups = AddrInfo(0x90226D9A, AddrType.BYTE)
        mushroom_alt_paths_unlocked = AddrInfo(0x902274E5, AddrType.BYTE)  # Bit 0 = Normal | Bit 1 = Hard
        flower_alt_paths_unlocked = AddrInfo(0x90227505, AddrType.BYTE)  # Bit 0 = Normal | Bit 1 = Hard
        star_alt_paths_unlocked = AddrInfo(0x90227525, AddrType.BYTE)  # Bit 0 = Normal | Bit 1 = Hard

    class Exhibition:
        tabs = AddrInfo(0x90226D38, AddrType.BYTE)
        mushroom_cup = AddrInfo(0x90226D39, AddrType.BYTE)
        flower_cup = AddrInfo(0x90226D3A, AddrType.BYTE)
        star_cup = AddrInfo(0x90226D3B, AddrType.BYTE)
        question_mark_cup = AddrInfo(0x90226D3C, AddrType.BYTE)

    class Characters:
        # All Byte
        mario = AddrInfo(0x90226839, AddrType.BYTE)
        luigi = AddrInfo(0x90226849, AddrType.BYTE)
        peach = AddrInfo(0x90226859, AddrType.BYTE)
        daisy = AddrInfo(0x90226869, AddrType.BYTE)
        yoshi = AddrInfo(0x90226879, AddrType.BYTE)
        wario = AddrInfo(0x90226889, AddrType.BYTE)
        waluigi = AddrInfo(0x90226899, AddrType.BYTE)
        donkey_kong = AddrInfo(0x902268A9, AddrType.BYTE)
        diddy_kong = AddrInfo(0x902268B9, AddrType.BYTE)
        toad = AddrInfo(0x902268C9, AddrType.BYTE)
        bowser = AddrInfo(0x902268D9, AddrType.BYTE)
        bowser_jr = AddrInfo(0x902268E9, AddrType.BYTE)
        moogle = AddrInfo(0x902268F9, AddrType.BYTE)
        cactuar = AddrInfo(0x90226909, AddrType.BYTE)
        ninja = AddrInfo(0x90226919, AddrType.BYTE)
        white_mage = AddrInfo(0x90226929, AddrType.BYTE)
        slime = AddrInfo(0x90226939, AddrType.BYTE)
        black_mage = AddrInfo(0x90226949, AddrType.BYTE)


class DodgeballAddresses:
    time = AddrInfo(0x804D99AB, AddrType.BYTE) 

    class Tournament:
        tabs = AddrInfo(0x90226DB0, AddrType.BYTE)
        normal_cups = AddrInfo(0x90226DB1, AddrType.BYTE)
        hard_cups = AddrInfo(0x90226DB2, AddrType.BYTE)
        mushroom_alt_paths_unlocked = AddrInfo(0x902284E5, AddrType.BYTE)  # Bit 0 = Normal | Bit 1 = Hard
        flower_alt_paths_unlocked = AddrInfo(0x90228505, AddrType.BYTE)  # Bit 0 = Normal | Bit 1 = Hard
        star_alt_paths_unlocked = AddrInfo(0x90228525, AddrType.BYTE)  # Bit 0 = Normal | Bit 1 = Hard

    class Exhibition:
        tabs = AddrInfo(0x90226D50, AddrType.BYTE)
        mushroom_cup = AddrInfo(0x90226D51, AddrType.BYTE)
        flower_cup = AddrInfo(0x90226D52, AddrType.BYTE)
        star_cup = AddrInfo(0x90226D53, AddrType.BYTE)
        question_mark_cup = AddrInfo(0x90226D54, AddrType.BYTE)

    class Characters:
        # All Byte
        mario = AddrInfo(0x90226AB9, AddrType.BYTE)
        luigi = AddrInfo(0x90226AC9, AddrType.BYTE)
        peach = AddrInfo(0x90226AD9, AddrType.BYTE)
        daisy = AddrInfo(0x90226AE9, AddrType.BYTE)
        yoshi = AddrInfo(0x90226AF9, AddrType.BYTE)
        wario = AddrInfo(0x90226B09, AddrType.BYTE)
        waluigi = AddrInfo(0x90226B19, AddrType.BYTE)
        donkey_kong = AddrInfo(0x90226B29, AddrType.BYTE)
        diddy_kong = AddrInfo(0x90226B39, AddrType.BYTE)
        toad = AddrInfo(0x90226B49, AddrType.BYTE)
        bowser = AddrInfo(0x90226B59, AddrType.BYTE)
        bowser_jr = AddrInfo(0x90226B69, AddrType.BYTE)
        moogle = AddrInfo(0x90226B79, AddrType.BYTE)
        cactuar = AddrInfo(0x90226B89, AddrType.BYTE)
        ninja = AddrInfo(0x90226B99, AddrType.BYTE)
        white_mage = AddrInfo(0x90226BA9, AddrType.BYTE)
        slime = AddrInfo(0x90226BB9, AddrType.BYTE)
        black_mage = AddrInfo(0x90226BC9, AddrType.BYTE)


class VolleyballAddresses:
    throw_timer = AddrInfo(0x805C1B50, AddrType.WORD, Pointers.Volleyball.ThrowTimeOffsets.b1)
    points_to_win = AddrInfo(0x804D7807, AddrType.BYTE)

    class Tournament:
        tabs = AddrInfo(0x90226DA4, AddrType.BYTE)
        normal_cups = AddrInfo(0x90226DA5, AddrType.BYTE)
        hard_cups = AddrInfo(0x90226DA6, AddrType.BYTE)
        mushroom_alt_paths_unlocked = AddrInfo(0x90227CE5, AddrType.BYTE)  # Bit 0 = Normal | Bit 1 = Hard
        flower_alt_paths_unlocked = AddrInfo(0x90227D05, AddrType.BYTE)  # Bit 0 = Normal | Bit 1 = Hard
        star_alt_paths_unlocked = AddrInfo(0x90227D25, AddrType.BYTE)  # Bit 0 = Normal | Bit 1 = Hard

    class Exhibition:
        tabs = AddrInfo(0x90226D44, AddrType.BYTE)
        mushroom_cup = AddrInfo(0x90226D45, AddrType.BYTE)
        flower_cup = AddrInfo(0x90226D46, AddrType.BYTE)
        star_cup = AddrInfo(0x90226D47, AddrType.BYTE)
        question_mark_cup = AddrInfo(0x90226D48, AddrType.BYTE)

    class Characters:
        # All Byte
        mario = AddrInfo(0x90226979, AddrType.BYTE)
        luigi = AddrInfo(0x90226989, AddrType.BYTE)
        peach = AddrInfo(0x90226999, AddrType.BYTE)
        daisy = AddrInfo(0x902269A9, AddrType.BYTE)
        yoshi = AddrInfo(0x902269B9, AddrType.BYTE)
        wario = AddrInfo(0x902269C9, AddrType.BYTE)
        waluigi = AddrInfo(0x902269D9, AddrType.BYTE)
        donkey_kong = AddrInfo(0x902269E9, AddrType.BYTE)
        diddy_kong = AddrInfo(0x902269F9, AddrType.BYTE)
        toad = AddrInfo(0x90226A09, AddrType.BYTE)
        bowser = AddrInfo(0x90226A19, AddrType.BYTE)
        bowser_jr = AddrInfo(0x90226A29, AddrType.BYTE)
        moogle = AddrInfo(0x90226A39, AddrType.BYTE)
        cactuar = AddrInfo(0x90226A49, AddrType.BYTE)
        ninja = AddrInfo(0x90226A59, AddrType.BYTE)
        white_mage = AddrInfo(0x90226A69, AddrType.BYTE)
        slime = AddrInfo(0x90226A79, AddrType.BYTE)
        black_mage = AddrInfo(0x90226A89, AddrType.BYTE)


class HockeyAddresses:
    time = AddrInfo(0x804D99CB, AddrType.BYTE) 

    class Tournament:
        tabs = AddrInfo(0x90226DBC, AddrType.BYTE)
        normal_cups = AddrInfo(0x90226DBD, AddrType.BYTE)
        hard_cups = AddrInfo(0x90226DBE, AddrType.BYTE)
        mushroom_alt_paths_unlocked = AddrInfo(0x90228CE5, AddrType.BYTE)  # Bit 0 = Normal | Bit 1 = Hard
        flower_alt_paths_unlocked = AddrInfo(0x90228D05, AddrType.BYTE)  # Bit 0 = Normal | Bit 1 = Hard
        star_alt_paths_unlocked = AddrInfo(0x90228D25, AddrType.BYTE)  # Bit 0 = Normal | Bit 1 = Hard

    class Exhibition:
        tabs = AddrInfo(0x90226D5C, AddrType.BYTE)
        mushroom_cup = AddrInfo(0x90226D5D, AddrType.BYTE)
        flower_cup = AddrInfo(0x90226D5E, AddrType.BYTE)
        star_cup = AddrInfo(0x90226D5F, AddrType.BYTE)
        question_mark_cup = AddrInfo(0x90226D60, AddrType.BYTE)

    class Characters:
        # All Byte
        mario = AddrInfo(0x90226BF9, AddrType.BYTE)
        luigi = AddrInfo(0x90226C09, AddrType.BYTE)
        peach = AddrInfo(0x90226C19, AddrType.BYTE)
        daisy = AddrInfo(0x90226C29, AddrType.BYTE)
        yoshi = AddrInfo(0x90226C39, AddrType.BYTE)
        wario = AddrInfo(0x90226C49, AddrType.BYTE)
        waluigi = AddrInfo(0x90226C59, AddrType.BYTE)
        donkey_kong = AddrInfo(0x90226C69, AddrType.BYTE)
        diddy_kong = AddrInfo(0x90226C79, AddrType.BYTE)
        toad = AddrInfo(0x90226C89, AddrType.BYTE)
        bowser = AddrInfo(0x90226C99, AddrType.BYTE)
        bowser_jr = AddrInfo(0x90226CA9, AddrType.BYTE)
        moogle = AddrInfo(0x90226CB9, AddrType.BYTE)
        cactuar = AddrInfo(0x90226CC9, AddrType.BYTE)
        ninja = AddrInfo(0x90226CD9, AddrType.BYTE)
        white_mage = AddrInfo(0x90226CE9, AddrType.BYTE)
        slime = AddrInfo(0x90226CF9, AddrType.BYTE)
        black_mage = AddrInfo(0x90226D09, AddrType.BYTE)


class SportsMixAddresses:
    is_sports_mix = AddrInfo(0x804D7913, AddrType.BYTE) 
    sports_mix_unlocked = AddrInfo(0x90226D98, AddrType.BYTE)  # Same as basketball tournament tabs, set to 11 if Sports Mix unlocked

    class Tournament:
        cups = AddrInfo(0x90226D9C, AddrType.BYTE)
        mushroom_alt_paths_unlocked = AddrInfo(0x902294E5, AddrType.BYTE)  # 0 = No | 8 = Yes
        flower_alt_paths_unlocked = AddrInfo(0x90229505, AddrType.BYTE)  # 0 = No | 8 = Yes
        star_alt_paths_unlocked = AddrInfo(0x90229525, AddrType.BYTE)  # 0 = No | 8 = Yes


class BossAddresses:
    behemoth_hp = AddrInfo(0x804D0F74, AddrType.FLOAT, Pointers.Boss.behemoth_hp_offsets)
    max_hp = AddrInfo(0x804D0F74, AddrType.FLOAT, Pointers.Boss.max_hp_offsets)  # Same base as behemoth_hp


class NTSCUAddresses:
    pass  # Remove pass once an address has been added


class PlayerInputs:
    P1_Dpad_Inputs = AddrInfo(0x804CDDA3, AddrType.BYTE)  # Upright: Bit 0: Left, Bit 1: Right, Bit 2: Down, Bit 3: Up
    # Sideways: Bit 0: Down, Bit 1: Up, Bit 2: Right, Bit 3: Left
    P1_Extension = AddrInfo(0x804CDDFC, AddrType.BYTE)  # 0 = None, 1 = Nunchuk


class GeckoCodes:
    gecko_codes_pal = {
        # One Character Random
        0x8013f8a0: b'\x4B\xEC\x09\x38',
        0x800001d8: b'\x38\x60\x00\x00\x2C\x17\x00\x01\x40\x82\x00\x0C\x72\xD6\xF0\x00\x62\xD6\x00\x50\x48\x13\xf6\xb8',

        # Fix Unlocks
        0x801c4418: b'\x7C\x00\x00\x39',
        0x801c3f2c: b'\x7C\x63\x18\x39',

        # No Fill Button
        0x801b75c4: b'\x4B\xE4\x8B\xEC',
        0x800001b0: b'\x7c\x8c\x7e\x70\x2c\x0c\x00\x01\x40\x82\x00\x14\x2c\x00\x00\x00\x40\x82\x00\x0c\x38\x80\x00\x00\x60\x84\x80\x50\x7c\x08\x02\xa6\x60\x00\x00\x00\x48\x1B\x73\xF4',

        # Select More than Once (ONLY WRITE WHEN IN THE MENU MODULE; only needs to be written after module loads)
        0x815B40B0: b'\x60\x00\x00\x00',
        0x815B40B4: b'\x60\x00\x00\x00',
        0x815B41A0: b'\x38\x60\x00\x01',
        0x815B41A4: b'\x4E\x80\x00\x20',
        0x81618F64: b'\x38\xA0\x00\x00',
        0x81619250: b'\x38\x00\x00\x03',
        0x8161925c: b'\x38\x00\x00\x03',
        0x81619268: b'\x38\x00\x00\x03',
        0x81619274: b'\x38\x00\x00\x03',
        0x816186b0: b'\x7E\x9E\xA3\x78',
        0x816188d4: b'\x72\x84\xF0\x00',
        0x8161868c: b'\x72\x9E\xF0\x00',
        0x81618898: b'\x72\x84\xF0\x00',
        0x8161b538: b'\x38\xA0\x00\x13',
    }

    gecko_codes_ntscu = {
        # One Character Random
        0x8013f81c: b'\x4B\xEC\x09\xBC',
        0x800001d8: b'\x38\x60\x00\x00\x2C\x17\x00\x01\x40\x82\x00\x0C\x72\xD6\xF0\x00\x62\xD6\x00\x50\x48\x13\xF6\x34',

        # No fix unlocks for NTSC-U currently

        # No Fill Button
        0x801b7540: b'\x4B\xE4\x8C\x70',
        0x800001b0: b'\x7c\x8c\x7e\x70\x2c\x0c\x00\x01\x40\x82\x00\x14\x2c\x00\x00\x00\x40\x82\x00\x0c\x38\x80\x00\x00\x60\x84\x80\x50\x7c\x08\x02\xa6\x60\x00\x00\x00\x48\x1B\x73\x70',

        # Select More than Once (ONLY WRITE WHEN IN THE MENU MODULE; only needs to be written after module loads)
        0x815B5270: b'\x60\x00\x00\x00',
        0x815B5274: b'\x60\x00\x00\x00',
        0x815B5360: b'\x38\x60\x00\x01',
        0x815B5364: b'\x4E\x80\x00\x20',
        0x8161a124: b'\x38\xA0\x00\x00',
        0x8161A410: b'\x38\x00\x00\x03',
        0x8161A41C: b'\x38\x00\x00\x03',
        0x8161A428: b'\x38\x00\x00\x03',
        0x8161A434: b'\x38\x00\x00\x03',
        0x81619870: b'\x7E\x9E\xA3\x78',
        0x81619A94: b'\x72\x84\xF0\x00',
        0x8161984C: b'\x72\x9E\xF0\x00',
        0x81619A58: b'\x72\x84\xF0\x00',
        0x8161C6F8: b'\x38\xA0\x00\x13',
    }