using UnityEngine;

namespace Kalyeah.Playtest
{
    public enum YoungstarHeroId
    {
        C01_Narda = 0,
        C02_Jumong = 1,
        C03_Inggo = 2,
        C04_Jopay = 3,
        C05_Oriang = 4,
        C06_Paeng = 5,
        C07_Kikay = 6,
        C08_Karding = 7,
        C09_Manoy = 8,
        C10_Tere = 9,
        C11_Pamela = 10,
        C12_Domeng = 11
    }

    public struct YoungstarHeroMeta
    {
        public YoungstarHeroId id;
        public string folderName;
        public string code;
        public string displayName;
        public string shortName;
        public string role;
        public string tagline;
        public string skill1Name;
        public string skill2Name;
        public string ultName;
        public string skill1Icon;
        public string skill2Icon;
        public string ultIcon;
        public Color accentColor;
    }

    public static class YoungstarRoster
    {
        public static readonly YoungstarHeroMeta[] All =
        {
            new YoungstarHeroMeta {
                id = YoungstarHeroId.C01_Narda, folderName = "C01_Narda", code = "C01", displayName = "NARDA", shortName = "C01 NARDA",
                role = "DUELIST", tagline = "Piko Blink Trickster & 1v1 Bato-Bato-Pik Champion",
                skill1Name = "Piko Blink", skill2Name = "Pitik Bulag", ultName = "Bato-Bato-Pik",
                skill1Icon = "HUDIcons/ico_piko_blink", skill2Icon = "HUDIcons/ico_pitik_bulag", ultIcon = "HUDIcons/ico_bato_bato_pik",
                accentColor = new Color(1.00f, 0.42f, 0.36f)
            },
            new YoungstarHeroMeta {
                id = YoungstarHeroId.C02_Jumong, folderName = "C02_Jumong", code = "C02", displayName = "JUMONG", shortName = "C02 JUMONG",
                role = "VANGUARD", tagline = "Sack Race Brawler & Luksong Baka Vault Slammer",
                skill1Name = "Sack Race Dash", skill2Name = "Jump Rope Snare", ultName = "Leapfrog Slam",
                skill1Icon = "HUDIcons/ico_sack_race_dash", skill2Icon = "HUDIcons/ico_jump_rope_snare", ultIcon = "HUDIcons/ico_leapfrog_slam_ult",
                accentColor = new Color(0.28f, 0.86f, 0.96f)
            },
            new YoungstarHeroMeta {
                id = YoungstarHeroId.C03_Inggo, folderName = "C03_Inggo", code = "C03", displayName = "INGGO", shortName = "C03 INGGO",
                role = "SKIRMISHER", tagline = "Saranggola Kite Glider & Homing Paper Plane Ace",
                skill1Name = "Paper Plane", skill2Name = "Kite Glide", ultName = "Kite Soar",
                skill1Icon = "HUDIcons/ico_paper_habulan", skill2Icon = "HUDIcons/ico_saranggola", ultIcon = "HUDIcons/ico_lipad_sipa",
                accentColor = new Color(0.98f, 0.72f, 0.24f)
            },
            new YoungstarHeroMeta {
                id = YoungstarHeroId.C04_Jopay, folderName = "C04_Jopay", code = "C04", displayName = "JOPAY", shortName = "C04 JOPAY",
                role = "SUPPORT", tagline = "Sili-Tubig Tag-Freezer & Tabo Splash Medic",
                skill1Name = "Water Rescue", skill2Name = "Pepper Tag", ultName = "Water Splash",
                skill1Icon = "HUDIcons/ico_jopay_water_rescue", skill2Icon = "HUDIcons/ico_jopay_pepper_tag", ultIcon = "HUDIcons/ico_jopay_water_splash",
                accentColor = new Color(1.00f, 0.48f, 0.78f)
            },
            new YoungstarHeroMeta {
                id = YoungstarHeroId.C05_Oriang, folderName = "C05_Oriang", code = "C05", displayName = "ORIANG", shortName = "C05 ORIANG",
                role = "SUPPORT", tagline = "Jackstone Hazard Setter & Langit-Lupa Reviver",
                skill1Name = "Jackstone Scatter", skill2Name = "Kadang Echo", ultName = "Langit-Lupa",
                skill1Icon = "HUDIcons/ico_oriang_jackstone_scatter", skill2Icon = "HUDIcons/ico_oriang_kadang_echo", ultIcon = "HUDIcons/ico_oriang_langit_lupa_ult",
                accentColor = new Color(0.68f, 0.52f, 0.98f)
            },
            new YoungstarHeroMeta {
                id = YoungstarHeroId.C06_Paeng, folderName = "C06_Paeng", code = "C06", displayName = "PAENG", shortName = "C06 PAENG",
                role = "SENTINEL", tagline = "Gagamba Flank Watcher & Bahay-Bahayan Fort Builder",
                skill1Name = "Spider Watch", skill2Name = "Can Knockdown", ultName = "Playhouse Wall",
                skill1Icon = "HUDIcons/ico_paeng_spider_watch", skill2Icon = "HUDIcons/ico_paeng_can_knockdown", ultIcon = "HUDIcons/ico_paeng_playhouse_wall",
                accentColor = new Color(0.32f, 0.90f, 0.56f)
            },
            new YoungstarHeroMeta {
                id = YoungstarHeroId.C07_Kikay, folderName = "C07_Kikay", code = "C07", displayName = "KIKAY", shortName = "C07 KIKAY",
                role = "INITIATOR", tagline = "Pog Flash Striker & Chinese Garter Snare",
                skill1Name = "Pog Flash", skill2Name = "Plane Scout", ultName = "Chinese Garter",
                skill1Icon = "HUDIcons/ico_kikay_pog_flash", skill2Icon = "HUDIcons/ico_kikay_paper_plane_scout", ultIcon = "HUDIcons/ico_kikay_chinese_garter",
                accentColor = new Color(1.00f, 0.64f, 0.32f)
            },
            new YoungstarHeroMeta {
                id = YoungstarHeroId.C08_Karding, folderName = "C08_Karding", code = "C08", displayName = "KARDING", shortName = "C08 KARDING",
                role = "RECON", tagline = "Salagubang Drone Pilot & Tagu-Taguan Seeker",
                skill1Name = "Beetle Scout", skill2Name = "Hiding Spot", ultName = "Seeker's Count",
                skill1Icon = "HUDIcons/ico_salagubang_scout", skill2Icon = "HUDIcons/ico_tagu_taguan_hide", ultIcon = "HUDIcons/ico_seekers_count_ult",
                accentColor = new Color(0.96f, 0.84f, 0.26f)
            },
            new YoungstarHeroMeta {
                id = YoungstarHeroId.C09_Manoy, folderName = "C09_Manoy", code = "C09", displayName = "MANOY", shortName = "C09 MANOY",
                role = "DUELIST", tagline = "Taya Speedster & Kariling Tire Striker",
                skill1Name = "Tag Runner", skill2Name = "You're It!", ultName = "Tire Roll",
                skill1Icon = "HUDIcons/ico_manoy_tag_runner", skill2Icon = "HUDIcons/ico_manoy_youre_it", ultIcon = "HUDIcons/ico_manoy_tire_roll",
                accentColor = new Color(0.24f, 0.82f, 0.78f)
            },
            new YoungstarHeroMeta {
                id = YoungstarHeroId.C10_Tere, folderName = "C10_Tere", code = "C10", displayName = "TERE", shortName = "C10 TERE",
                role = "CONTROLLER", tagline = "Dr. Kwak-Kwak Tether & Trumpo Dizzy Spinner",
                skill1Name = "Kwak Knot", skill2Name = "Goma Sleep", ultName = "Trumpo Daze",
                skill1Icon = "HUDIcons/ico_tere_kwak_knot", skill2Icon = "HUDIcons/ico_tere_goma_sleep", ultIcon = "HUDIcons/ico_tere_trumpo_daze",
                accentColor = new Color(0.95f, 0.38f, 0.52f)
            },
            new YoungstarHeroMeta {
                id = YoungstarHeroId.C11_Pamela, folderName = "C11_Pamela", code = "C11", displayName = "PAMELA", shortName = "C11 PAMELA",
                role = "CONTROLLER", tagline = "Holens Marble Spiller & Bangkang Papel Pilot",
                skill1Name = "Marble Spill", skill2Name = "Patintero Guard", ultName = "Paper Swan Boat",
                skill1Icon = "HUDIcons/ico_pamela_marble_spill", skill2Icon = "HUDIcons/ico_pamela_patintero_ambush", ultIcon = "HUDIcons/ico_pamela_paper_swan_boat",
                accentColor = new Color(0.46f, 0.76f, 1.00f)
            },
            new YoungstarHeroMeta {
                id = YoungstarHeroId.C12_Domeng, folderName = "C12_Domeng", code = "C12", displayName = "DOMENG", shortName = "C12 DOMENG",
                role = "VANGUARD", tagline = "Hilahang Lubid Hooker & Pulbos Smoke Tank",
                skill1Name = "Tug Hook", skill2Name = "Hobby Horse", ultName = "Powder Puff",
                skill1Icon = "HUDIcons/ico_domeng_tug_hook", skill2Icon = "HUDIcons/ico_domeng_hobby_horse", ultIcon = "HUDIcons/ico_domeng_powder_puff",
                accentColor = new Color(0.58f, 0.92f, 0.36f)
            },
        };

        public static YoungstarHeroMeta Get(YoungstarHeroId id)
        {
            int idx = Mathf.Clamp((int)id, 0, All.Length - 1);
            return All[idx];
        }
    }
}
