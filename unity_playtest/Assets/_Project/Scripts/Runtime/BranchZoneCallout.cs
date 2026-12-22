using System;
using System.Collections.Generic;
using UnityEngine;

namespace Branch.Gameplay
{
    public enum BranchZoneEra
    {
        Neutral = 0,
        Colonial1896 = 1,
        ModernLrt2026 = 2,
        TimeForkMid = 3,
        AttackerStaging = 4,
        DefenderSpine = 5,
        Underpass2026 = 6
    }

    public enum BranchZoneId
    {
        Attacker_Spawn = 0,
        Sangang_Daan = 1,
        Calle_Escolta = 2,
        A_Cloister = 3,
        A_Site_1896Plaza = 4,
        A_Azotea = 5,
        Estero_Bridge = 6,
        Mid_Escolta = 7,
        Mid_Arcade = 8,
        Zaguan = 9,
        Imprenta = 10,
        Karinderya = 11,
        Mid_Footbridge = 12,
        Bridge_Gate = 13,
        B_Avenida = 14,
        B_Concourse = 15,
        B_Site_LRTCarriedo = 16,
        B_Underpass = 17,
        LRT_Ramp = 18,
        Defender_Spawn = 19
    }

    /// <summary>
    /// Zero-GC tactical zone trigger for Map #1 BRANCH.
    /// - Preserves zone-specific footstep audio radii (24m standard vs 30m metallic Mid Footbridge).
    /// - V8 HUD Cleanup: Strictly exposes ONLY "BRIDGE A" or "BRIDGE B" as CurrentZoneName when inside
    ///   an objective bridge site; all non-site place callouts (Sangang-Daan, Escolta, Carriedo, Spawns, etc.)
    ///   resolve to string.Empty so the HUD callout pill remains completely hidden outside Bridge A &amp; B.
    /// </summary>
    [DisallowMultipleComponent]
    [RequireComponent(typeof(BoxCollider))]
    public sealed class BranchZoneCallout : MonoBehaviour
    {
        public const string BridgeALabel = "BRIDGE A";
        public const string BridgeBLabel = "BRIDGE B";

        public static readonly List<BranchZoneCallout> ActiveZones = new List<BranchZoneCallout>(24);

        public static string CurrentZoneName { get; private set; } = string.Empty;
        public static BranchZoneId CurrentZoneId { get; private set; } = BranchZoneId.Attacker_Spawn;
        public static BranchZoneEra CurrentZoneEra { get; private set; } = BranchZoneEra.TimeForkMid;
        public static float CurrentFootstepRadius { get; private set; } = 24.0f;
        public static BranchZoneCallout CurrentZone { get; private set; }
        public static bool IsInBridgeSite =>
            string.Equals(CurrentZoneName, BridgeALabel, StringComparison.Ordinal) ||
            string.Equals(CurrentZoneName, BridgeBLabel, StringComparison.Ordinal);

        public static event Action<string, BranchZoneEra> OnZoneChanged;
        public static event Action<BranchZoneCallout> OnZoneCalloutChanged;

        [Header("Callout Identity (branch_minimap.png)")]
        public BranchZoneId zoneEnum = BranchZoneId.Sangang_Daan;
        public string zoneId = "Sangang_Daan";
        public string zoneDisplayName = "Sangang-Daan";
        public BranchZoneEra era = BranchZoneEra.TimeForkMid;
        [Tooltip("Higher priority wins when vertical strata overlap (e.g. Footbridge=28, Underpass=26, Heaven=24, Site=15, Lane=10).")]
        public int priority = 10;
        [Tooltip("24.0m standard masonry/asphalt; 30.0m metallic steel deck on Mid_Footbridge.")]
        public float footstepRadiusMeters = 24.0f;
        public Color zoneAccentColor = new Color(0.95f, 0.72f, 0.42f, 1.0f);

        private BoxCollider m_TriggerBox;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        private static void ResetStatics()
        {
            ActiveZones.Clear();
            CurrentZoneName = string.Empty;
            CurrentZoneId = BranchZoneId.Attacker_Spawn;
            CurrentZoneEra = BranchZoneEra.TimeForkMid;
            CurrentFootstepRadius = 24.0f;
            CurrentZone = null;
            OnZoneChanged = null;
            OnZoneCalloutChanged = null;
        }

        private void Awake()
        {
            m_TriggerBox = GetComponent<BoxCollider>();
            if (m_TriggerBox != null)
                m_TriggerBox.isTrigger = true;
        }

        private void OnEnable()
        {
            if (m_TriggerBox == null)
                m_TriggerBox = GetComponent<BoxCollider>();
            if (!ActiveZones.Contains(this))
                ActiveZones.Add(this);
        }

        private void OnDisable()
        {
            ActiveZones.Remove(this);
            if (CurrentZone == this)
                ClearActiveZone();
        }

        public bool ContainsWorldPoint(Vector3 worldPos)
        {
            if (m_TriggerBox == null)
                m_TriggerBox = GetComponent<BoxCollider>();
            if (m_TriggerBox == null)
                return false;

            Vector3 local = transform.InverseTransformPoint(worldPos) - m_TriggerBox.center;
            Vector3 half = m_TriggerBox.size * 0.5f;
            return Mathf.Abs(local.x) <= half.x
                && Mathf.Abs(local.y) <= half.y
                && Mathf.Abs(local.z) <= half.z;
        }

        private void OnTriggerEnter(Collider other)
        {
            if (other == null)
                return;
            if (other.GetComponentInParent<Kalyeah.Playtest.BlendYoungstarTPSController>() == null)
                return;

            if (CurrentZone == null || priority >= CurrentZone.priority)
                SetActiveZone(this);
        }

        private void OnTriggerExit(Collider other)
        {
            if (other == null)
                return;
            var hero = other.GetComponentInParent<Kalyeah.Playtest.BlendYoungstarTPSController>();
            if (hero == null)
                return;

            if (CurrentZone == this)
                ResolveZoneAtPosition(hero.transform.position + new Vector3(0f, 0.65f, 0f));
        }

        /// <summary>
        /// Zero-GC highest-priority zone lookup at any world coordinate.
        /// Updates footstep audio radius for all zones (including 30m Mid Footbridge),
        /// while returning ONLY "BRIDGE A", "BRIDGE B", or string.Empty for the HUD.
        /// </summary>
        public static string ResolveZoneAtPosition(Vector3 worldPos)
        {
            BranchZoneCallout best = FindHighestPriorityZoneAtPosition(worldPos);
            if (best != null)
            {
                SetActiveZone(best);
                return CurrentZoneName;
            }

            ClearActiveZone();
            return string.Empty;
        }

        /// <summary>
        /// Pure read-only zero-GC lookup returning "BRIDGE A", "BRIDGE B", or string.Empty
        /// at a world position without mutating static audio radius or firing events.
        /// </summary>
        public static string ResolveBridgeLabelAtPosition(Vector3 worldPos)
        {
            BranchZoneCallout best = FindHighestPriorityZoneAtPosition(worldPos);
            if (best == null)
                return string.Empty;
            return ResolveBridgeHudLabel(best.zoneEnum, best.zoneId, best.zoneDisplayName);
        }

        /// <summary>
        /// Strictly resolves a BranchZoneCallout identity into ONLY "BRIDGE A", "BRIDGE B", or string.Empty.
        /// All non-site place callouts (Sangang-Daan, Calle Escolta, Mid Arcade, Carriedo, Spawns, etc.)
        /// are suppressed so they never appear on the HUD.
        /// </summary>
        public static string ResolveBridgeHudLabel(BranchZoneId zoneEnum, string zoneId, string zoneDisplayName)
        {
            if (zoneEnum == BranchZoneId.A_Site_1896Plaza)
                return BridgeALabel;
            if (zoneEnum == BranchZoneId.B_Site_LRTCarriedo)
                return BridgeBLabel;

            string fromId = FilterHudBridgeLabel(zoneId);
            if (!string.IsNullOrEmpty(fromId))
                return fromId;

            return FilterHudBridgeLabel(zoneDisplayName);
        }

        /// <summary>
        /// Filters any raw zone/site string down to strictly "BRIDGE A", "BRIDGE B", or string.Empty.
        /// Rejects all non-site callouts (including Bridge Gate, Estero Bridge, Mid Footbridge,
        /// A Cloister, A Azotea, B Avenida, B Concourse, B Underpass, Sangang-Daan, Spawns, etc.).
        /// </summary>
        public static string FilterHudBridgeLabel(string rawLabel)
        {
            if (string.IsNullOrWhiteSpace(rawLabel))
                return string.Empty;

            string upper = rawLabel.Trim().ToUpperInvariant();
            if (string.Equals(upper, "A", StringComparison.Ordinal) ||
                ContainsBoundedToken(upper, "BRIDGE A") ||
                ContainsBoundedToken(upper, "BRIDGE_A") ||
                ContainsBoundedToken(upper, "BRIDGE-A") ||
                ContainsBoundedToken(upper, "A SITE") ||
                ContainsBoundedToken(upper, "A_SITE") ||
                ContainsBoundedToken(upper, "A-SITE") ||
                ContainsBoundedToken(upper, "SITE A") ||
                ContainsBoundedToken(upper, "SITE_A") ||
                ContainsBoundedToken(upper, "SITE-A"))
            {
                return BridgeALabel;
            }

            if (string.Equals(upper, "B", StringComparison.Ordinal) ||
                ContainsBoundedToken(upper, "BRIDGE B") ||
                ContainsBoundedToken(upper, "BRIDGE_B") ||
                ContainsBoundedToken(upper, "BRIDGE-B") ||
                ContainsBoundedToken(upper, "B SITE") ||
                ContainsBoundedToken(upper, "B_SITE") ||
                ContainsBoundedToken(upper, "B-SITE") ||
                ContainsBoundedToken(upper, "SITE B") ||
                ContainsBoundedToken(upper, "SITE_B") ||
                ContainsBoundedToken(upper, "SITE-B"))
            {
                return BridgeBLabel;
            }

            return string.Empty;
        }

        public static bool TryParseZoneId(string id, out BranchZoneId parsed)
        {
            return Enum.TryParse(id, true, out parsed);
        }

        private static BranchZoneCallout FindHighestPriorityZoneAtPosition(Vector3 worldPos)
        {
            BranchZoneCallout best = null;
            int bestPrio = int.MinValue;

            for (int i = 0; i < ActiveZones.Count; i++)
            {
                BranchZoneCallout z = ActiveZones[i];
                if (z == null || !z.isActiveAndEnabled)
                    continue;
                if (z.priority >= bestPrio && z.ContainsWorldPoint(worldPos))
                {
                    best = z;
                    bestPrio = z.priority;
                }
            }

            return best;
        }

        private static bool ContainsBoundedToken(string upperText, string token)
        {
            int searchFrom = 0;
            int textLen = upperText.Length;
            int tokLen = token.Length;

            while (searchFrom <= textLen - tokLen)
            {
                int idx = upperText.IndexOf(token, searchFrom, StringComparison.Ordinal);
                if (idx < 0)
                    return false;

                bool leftOk = idx == 0 || IsTokenDelimiter(upperText[idx - 1]);
                int end = idx + tokLen;
                bool rightOk = end == textLen || IsTokenDelimiter(upperText[end]);
                if (leftOk && rightOk)
                    return true;

                searchFrom = idx + 1;
            }

            return false;
        }

        private static bool IsTokenDelimiter(char c)
        {
            return c == ' ' || c == '_' || c == '-' || c == '\u00B7' || c == '(' || c == ')' || c == '/' || c == ':' || c == '.';
        }

        private static void SetActiveZone(BranchZoneCallout zone)
        {
            if (zone == null)
                return;

            string hudLabel = ResolveBridgeHudLabel(zone.zoneEnum, zone.zoneId, zone.zoneDisplayName);
            bool changed = CurrentZone != zone || !string.Equals(CurrentZoneName, hudLabel, StringComparison.Ordinal);
            CurrentZone = zone;
            CurrentZoneId = zone.zoneEnum;
            CurrentZoneName = hudLabel;
            CurrentZoneEra = zone.era;
            CurrentFootstepRadius = zone.footstepRadiusMeters > 1f ? zone.footstepRadiusMeters : 24.0f;

            if (changed)
            {
                OnZoneChanged?.Invoke(CurrentZoneName, CurrentZoneEra);
                OnZoneCalloutChanged?.Invoke(zone);
            }
        }

        private static void ClearActiveZone()
        {
            bool changed = CurrentZone != null || !string.IsNullOrEmpty(CurrentZoneName);
            CurrentZone = null;
            CurrentZoneName = string.Empty;
            CurrentZoneEra = BranchZoneEra.Neutral;
            CurrentFootstepRadius = 24.0f;

            if (changed)
            {
                OnZoneChanged?.Invoke(string.Empty, BranchZoneEra.Neutral);
                OnZoneCalloutChanged?.Invoke(null);
            }
        }
    }
}
