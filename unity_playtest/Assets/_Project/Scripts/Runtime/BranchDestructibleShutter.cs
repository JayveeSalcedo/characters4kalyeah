using System;
using System.Collections.Generic;
using Branch.Rendering;
using UnityEngine;

namespace Branch.Gameplay
{
    /// <summary>
    /// V2 Destructible Manila Shutter (Imprenta 4.2m hardwood tablero & Karinderya 4.0m W / 4.4m E steel rolap).
    /// Locked to V2 P1-3 & Lock #6:
    /// - 400 HP (~12 rifle shots / ~1.3s), gun-damageable (NOT melee-only!).
    /// - 55% Medium/High-Pen bullet bleed while intact.
    /// - 55.0m loud shatter audio event upon destruction.
    /// - Drives RSUV bits 24..31 crack/wear pulse with zero MaterialPropertyBlocks.
    /// </summary>
    [DisallowMultipleComponent]
    public sealed class BranchDestructibleShutter : MonoBehaviour
    {
        public static readonly List<BranchDestructibleShutter> ActiveShutters = new List<BranchDestructibleShutter>(8);

        public static event Action<BranchDestructibleShutter, Vector3, float> OnShutterShattered;
        public static event Action<BranchDestructibleShutter, float> OnShutterDamaged;

        [Header("V2 Shutter Contract")]
        public string shutterId = "Shutter_Imprenta_North";
        public string materialKind = "hardwood_tablero";
        public float maxHealth = 400.0f;
        [Range(0f, 1f)]
        public float intactPenetrationMultiplier = 0.55f;
        public float shatterAudioRadius = 55.0f;

        [Header("Visual & Collider References")]
        public MeshRenderer shutterRenderer;
        public Collider blockingCollider;
        public GameObject intactVisualRoot;
        public RendererUserValueAuthoring rsuvAuthoring;

        private float m_CurrentHealth;
        private bool m_IsDestroyed;

        public float CurrentHealth => m_CurrentHealth;
        public bool IsDestroyed => m_IsDestroyed;
        public float DamageNormalized => maxHealth > 0f ? Mathf.Clamp01(1f - (m_CurrentHealth / maxHealth)) : 1f;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        private static void ResetStatics()
        {
            ActiveShutters.Clear();
            OnShutterShattered = null;
            OnShutterDamaged = null;
        }

        private void Awake()
        {
            if (shutterRenderer == null)
                shutterRenderer = GetComponentInChildren<MeshRenderer>();
            if (blockingCollider == null)
                blockingCollider = GetComponentInChildren<Collider>();
            if (rsuvAuthoring == null)
                rsuvAuthoring = GetComponent<RendererUserValueAuthoring>();

            m_CurrentHealth = Mathf.Max(1f, maxHealth);
            m_IsDestroyed = false;
        }

        private void OnEnable()
        {
            if (!ActiveShutters.Contains(this))
                ActiveShutters.Add(this);
            PushDamageRsuv();
        }

        private void OnDisable()
        {
            ActiveShutters.Remove(this);
        }

        public void ApplyDamage(float amount)
        {
            ApplyDamage(amount, transform.position);
        }

        public void ApplyDamage(float amount, Vector3 hitWorldPos)
        {
            if (m_IsDestroyed || amount <= 0f)
                return;

            m_CurrentHealth = Mathf.Max(0f, m_CurrentHealth - amount);
            PushDamageRsuv();
            OnShutterDamaged?.Invoke(this, m_CurrentHealth);

            if (m_CurrentHealth <= 0f)
                Shatter(hitWorldPos);
        }

        public void Shatter()
        {
            Shatter(transform.position);
        }

        public void Shatter(Vector3 shatterPos)
        {
            if (m_IsDestroyed)
                return;

            m_CurrentHealth = 0f;
            m_IsDestroyed = true;

            if (blockingCollider != null)
                blockingCollider.enabled = false;
            if (intactVisualRoot != null)
                intactVisualRoot.SetActive(false);
            else if (shutterRenderer != null)
                shutterRenderer.enabled = false;

            OnShutterShattered?.Invoke(this, shatterPos, shatterAudioRadius);
        }

        public void ResetShutter()
        {
            m_CurrentHealth = Mathf.Max(1f, maxHealth);
            m_IsDestroyed = false;

            if (blockingCollider != null)
                blockingCollider.enabled = true;
            if (intactVisualRoot != null)
                intactVisualRoot.SetActive(true);
            else if (shutterRenderer != null)
                shutterRenderer.enabled = true;

            PushDamageRsuv();
        }

        public static void ResetAllShutters()
        {
            for (int i = 0; i < ActiveShutters.Count; i++)
            {
                if (ActiveShutters[i] != null)
                    ActiveShutters[i].ResetShutter();
            }
        }

        private void PushDamageRsuv()
        {
            float dmg = DamageNormalized;
            if (rsuvAuthoring != null)
            {
                rsuvAuthoring.SetEventPulse(dmg);
            }
            else if (shutterRenderer != null)
            {
                uint packed = RendererUserValueAuthoring.PackEnvironment(eventPulse: dmg);
                shutterRenderer.SetShaderUserValue(packed);
            }
        }
    }
}
