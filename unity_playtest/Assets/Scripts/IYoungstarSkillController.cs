using UnityEngine;

namespace Kalyeah.Playtest
{
    public struct YoungstarSkillSlotHUD
    {
        public string keyLabel;         // "Z", "C", "X"
        public string title;            // e.g. "PAPER PLANE"
        public string subtitle;         // e.g. "Z · PREVIEW", "2 CHG", "SOAR! (5)"
        public string mobileTag;        // e.g. "PLANE", "GLIDE x2", "SOAR!"
        public string iconResource;     // e.g. "HUDIcons/ico_paper_habulan"
        public Color accentColor;
        public bool isActiveOrHot;
        public bool isOnCooldown;
    }

    public struct YoungstarMobileActionOverrides
    {
        public bool overrideFire;
        public string fireLabel;
        public Color fireRingColor;
        public bool overrideSecondaryOnAimBtn;
        public string secondaryLabel;
        public Color secondaryRingColor;
    }

    /// <summary>
    /// Shared breakable deployable gadget contract (used by C06_Paeng Gagamba Spider Watch,
    /// C06_Paeng Bahay-Bahayan Cardboard Fort, and future shootable Youngstar gadgets).
    /// Triggered directly by SlingshotProjectile on Tirador marble impact!
    /// </summary>
    public interface IKalyeahBreakableGadget
    {
        void TakeGadgetDamage(float damage, Vector3 hitPoint);
    }

    /// <summary>
    /// Shared skill controller contract implemented by all 9 remaining Youngstars
    /// (C03_Inggo, C04_Jopay, C05_Oriang, C06_Paeng, C07_Kikay, C09_Manoy, C10_Tere, C11_Pamela, C12_Domeng).
    /// Integrates seamlessly with BlendYoungstarTPSController, PlaytestSceneHUD, MobileTouchControls, and SlingshotProjectile
    /// without altering existing C01_Narda, C02_Jumong, or C08_Karding controllers.
    /// </summary>
    public interface IYoungstarSkillController
    {
        bool IsSkillEquipped { get; }
        bool IsFullBodyActionLocked { get; }
        bool WantsUpperBodySkillLayer { get; }
        bool ShouldHideSlingshot { get; }
        bool SuppressesGravityAndCC { get; }      // True during aerial Kite Glide / Kite Soar / Charge!
        float MoveSpeedMultiplier { get; }        // 1.0f default; buffs/channel slows return != 1.0f
        float JumpHeightMultiplier { get; }       // 1.0f default
        string ActivePromptBanner { get; }

        void TriggerSkillSlot(int slot);          // 1=[Z], 2=[C], 3=[X]
        void FireEquippedSkillPrimary();          // LMB / Mobile Fire
        void FireEquippedSkillSecondary();        // RMB / Mobile Alt
        void CancelEquip(bool playReturnIdle);

        // Optional gameplay hooks (default no-op in base/impl):
        bool TryDriveExclusiveSkillCamera(Transform camTr, Camera cam);
        float GetSkillFovOffset();
        bool TryGetHomingTiradorTarget(Vector3 aimOrigin, Vector3 aimDir, out BlendTargetBot homingBot);
        void OnTiradorShotFired(SlingshotProjectile proj, BlendTargetBot homingBot);
        void OnTiradorHitBot(BlendTargetBot bot, float damage);

        YoungstarSkillSlotHUD GetSkillSlotHUD(int slot); // 1, 2, 3
        YoungstarMobileActionOverrides GetMobileActionOverrides();
    }
}
