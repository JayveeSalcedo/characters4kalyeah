using UnityEngine;

namespace Kalyeah.Playtest
{
    /// <summary>
    /// Zero-Leak Pooled Tirador Stone Projectile + Procedural Audio Synthesizer (copied from KALYEAH_Playtest_Unity).
    /// Scales speed (38 -> 66 m/s), gravity arc (12.5 -> 5.2), scale & golden trail cleanly by Hybrid DrawCharge (0..1).
    /// </summary>
    public class SlingshotProjectile : MonoBehaviour
    {
        public float speed = 42f;
        public float gravity = 11f;
        public float lifetime = 3.0f;
        public LayerMask hitMask = ~0;

        // Team ownership & attribution (0 = Breakers / Player team, 1 = Keepers / Enemy team)
        public int ownerTeam = 0;
        public string ownerLabel = "YOU";
        public YoungstarHeroId ownerHero = YoungstarHeroId.C01_Narda;
        public float overrideDamage = -1f;
        public Transform ignoreRoot;

        // Optional homing & hit callback hooks (used by C03_Inggo Saranggola Mark homing stones & skill on-hit passives!)
        public BlendTargetBot homingTarget;
        public float homingTurnDegPerSec = 360f;
        public Color homingTrailColor;
        public System.Action<BlendTargetBot, float> onHitBotCallback;

        private Vector3 _velocity;
        private float _age;
        private float _charge01;
        private bool _active;
        private bool _homingTrailApplied;
        private TrailRenderer _trail;
        private Renderer _rend;

        private const int POOL_SIZE = 24;
        private const int FX_POOL_SIZE = 16;
        private static SlingshotProjectile[] _pool;
        private static int _poolCursor;
        private static GameObject[] _fxPool;
        private static float[] _fxHideAt;
        private static int _fxCursor;
        private static Transform _poolRoot;

        private static Material _quickStoneMat;
        private static Material _chargedStoneMat;
        private static Material _enemyStoneMat;
        private static Material _trailMat;
        private static Material _hitSparkMat;
        private static Material _dustMat;

        private static void EnsureSharedMaterials()
        {
            if (_quickStoneMat != null) return;
            Shader unlit = Shader.Find("Universal Render Pipeline/Unlit");
            Shader lit = Shader.Find("Universal Render Pipeline/Lit");
            Shader fallback = unlit != null ? unlit : Shader.Find("Sprites/Default");

            _quickStoneMat = new Material(lit != null ? lit : fallback) { name = "MAT_TiradorStone_Quick" };
            if (_quickStoneMat.HasProperty("_BaseColor")) _quickStoneMat.SetColor("_BaseColor", new Color(0.76f, 0.70f, 0.60f, 1.0f));
            if (_quickStoneMat.HasProperty("_Smoothness")) _quickStoneMat.SetFloat("_Smoothness", 0.25f);

            _chargedStoneMat = new Material(fallback) { name = "MAT_TiradorStone_Charged" };
            if (_chargedStoneMat.HasProperty("_BaseColor")) _chargedStoneMat.SetColor("_BaseColor", new Color(1.0f, 0.84f, 0.28f, 1.0f));

            _enemyStoneMat = new Material(fallback) { name = "MAT_TiradorStone_Enemy" };
            if (_enemyStoneMat.HasProperty("_BaseColor")) _enemyStoneMat.SetColor("_BaseColor", new Color(1.0f, 0.26f, 0.20f, 1.0f));

            _trailMat = new Material(fallback) { name = "MAT_TiradorTrail" };
            if (_trailMat.HasProperty("_BaseColor")) _trailMat.SetColor("_BaseColor", Color.white);

            _hitSparkMat = new Material(fallback) { name = "MAT_TiradorHitSpark" };
            if (_hitSparkMat.HasProperty("_BaseColor")) _hitSparkMat.SetColor("_BaseColor", new Color(1.0f, 0.88f, 0.36f, 1.0f));

            _dustMat = new Material(fallback) { name = "MAT_StreetStoneDust" };
            if (_dustMat.HasProperty("_BaseColor")) _dustMat.SetColor("_BaseColor", new Color(0.92f, 0.88f, 0.80f, 0.85f));
        }

        private static void EnsurePool()
        {
            EnsureSharedMaterials();
            if (_poolRoot != null && _pool != null) return;

            var rootGo = new GameObject("Kalyeah_TiradorPool");
            _poolRoot = rootGo.transform;

            _pool = new SlingshotProjectile[POOL_SIZE];
            _poolCursor = 0;
            for (int i = 0; i < POOL_SIZE; i++)
            {
                GameObject go = GameObject.CreatePrimitive(PrimitiveType.Sphere);
                go.name = $"TiradorStone_{i:00}";
                go.transform.SetParent(_poolRoot, false);
                var col = go.GetComponent<Collider>();
                if (col != null) Destroy(col);

                var rend = go.GetComponent<Renderer>();
                if (rend != null) rend.sharedMaterial = _quickStoneMat;

                var tr = go.AddComponent<TrailRenderer>();
                tr.sharedMaterial = _trailMat;
                tr.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
                tr.receiveShadows = false;
                tr.minVertexDistance = 0.04f;

                var p = go.AddComponent<SlingshotProjectile>();
                p._trail = tr;
                p._rend = rend;
                go.SetActive(false);
                _pool[i] = p;
            }

            _fxPool = new GameObject[FX_POOL_SIZE];
            _fxHideAt = new float[FX_POOL_SIZE];
            _fxCursor = 0;
            for (int i = 0; i < FX_POOL_SIZE; i++)
            {
                GameObject fx = GameObject.CreatePrimitive(PrimitiveType.Sphere);
                fx.name = $"TiradorHitFX_{i:00}";
                fx.transform.SetParent(_poolRoot, false);
                var col = fx.GetComponent<Collider>();
                if (col != null) Destroy(col);
                var rend = fx.GetComponent<Renderer>();
                if (rend != null)
                {
                    rend.sharedMaterial = _hitSparkMat;
                    rend.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
                    rend.receiveShadows = false;
                }
                fx.SetActive(false);
                _fxPool[i] = fx;
            }
        }

        public static SlingshotProjectile SpawnAndLaunch(
            Vector3 muzzle,
            Vector3 direction,
            float charge01,
            LayerMask mask,
            int team = 0,
            string shooterLabel = "YOU",
            YoungstarHeroId shooterHero = YoungstarHeroId.C01_Narda,
            float customDamage = -1f,
            Transform shooterRoot = null)
        {
            EnsurePool();
            charge01 = Mathf.Clamp01(charge01);

            SlingshotProjectile p = _pool[_poolCursor];
            _poolCursor = (_poolCursor + 1) % POOL_SIZE;

            p.ownerTeam = team;
            p.ownerLabel = string.IsNullOrEmpty(shooterLabel) ? (team == 0 ? "BREAKER" : "KEEPER") : shooterLabel;
            p.ownerHero = shooterHero;
            p.overrideDamage = customDamage;
            p.ignoreRoot = shooterRoot;
            p.homingTarget = null;
            p.homingTurnDegPerSec = 360f;
            p.homingTrailColor = default;
            p.onHitBotCallback = null;
            p._homingTrailApplied = false;

            p.transform.position = muzzle;
            float s = Mathf.Lerp(0.056f, 0.072f, charge01);
            p.transform.localScale = new Vector3(s * 1.15f, s * 0.85f, s * 1.05f);
            p.transform.rotation = Quaternion.LookRotation(direction.normalized, Vector3.up);

            bool isEnemy = team != 0;
            if (p._rend != null)
                p._rend.sharedMaterial = isEnemy ? _enemyStoneMat : (charge01 > 0.55f ? _chargedStoneMat : _quickStoneMat);

            if (p._trail != null)
            {
                p._trail.Clear();
                p._trail.time = isEnemy ? 0.16f : Mathf.Lerp(0.10f, 0.21f, charge01);
                p._trail.startWidth = isEnemy ? 0.052f : Mathf.Lerp(0.036f, 0.068f, charge01);
                p._trail.endWidth = 0.004f;
                p._trail.startColor = isEnemy
                    ? new Color(1.00f, 0.30f, 0.22f, 0.96f)
                    : Color.Lerp(new Color(0.95f, 0.90f, 0.72f, 0.85f), new Color(1.00f, 0.86f, 0.28f, 0.98f), charge01);
                p._trail.endColor = isEnemy
                    ? new Color(1.00f, 0.14f, 0.10f, 0.0f)
                    : Color.Lerp(new Color(0.85f, 0.78f, 0.65f, 0.0f), new Color(1.00f, 0.45f, 0.10f, 0.0f), charge01);
            }

            p.speed = isEnemy ? 34f : Mathf.Lerp(38f, 66f, charge01);
            p.gravity = isEnemy ? 7.5f : Mathf.Lerp(12.5f, 5.2f, charge01);
            p.lifetime = 2.8f;
            p.hitMask = mask;
            p._charge01 = charge01;
            p.gameObject.SetActive(true);
            p.Launch(direction);
            return p;
        }

        public static void SpawnPavementDustBurst(Vector3 pos, float scale = 0.14f)
        {
            EnsurePool();
            for (int k = 0; k < 3; k++)
            {
                GameObject fx = _fxPool[_fxCursor];
                int slot = _fxCursor;
                _fxCursor = (_fxCursor + 1) % FX_POOL_SIZE;
                if (fx == null) continue;
                var r = fx.GetComponent<Renderer>();
                if (r != null) r.sharedMaterial = _dustMat;
                Vector3 jitter = new Vector3(
                    Mathf.Cos(k * 2.094f) * 0.065f,
                    0.025f + k * 0.015f,
                    Mathf.Sin(k * 2.094f) * 0.065f);
                fx.transform.position = pos + jitter;
                fx.transform.localScale = Vector3.one * (scale * (0.75f + k * 0.22f));
                fx.SetActive(true);
                _fxHideAt[slot] = Time.time + 0.24f + k * 0.04f;
            }
        }

        public static void TickFxPool()
        {
            if (_fxPool == null) return;
            float now = Time.time;
            for (int i = 0; i < FX_POOL_SIZE; i++)
            {
                GameObject fx = _fxPool[i];
                if (fx != null && fx.activeSelf)
                {
                    if (now >= _fxHideAt[i])
                    {
                        fx.SetActive(false);
                    }
                    else
                    {
                        fx.transform.localScale = Vector3.Lerp(fx.transform.localScale, Vector3.zero, Time.deltaTime * 8.5f);
                        fx.transform.position += Vector3.up * (Time.deltaTime * 0.35f);
                    }
                }
            }
        }

        public void Launch(Vector3 direction)
        {
            _velocity = direction.normalized * speed;
            _age = 0f;
            _active = true;
            if (_trail != null) _trail.Clear();
        }

        private void DeactivatePooled()
        {
            _active = false;
            homingTarget = null;
            onHitBotCallback = null;
            ignoreRoot = null;
            overrideDamage = -1f;
            _homingTrailApplied = false;
            gameObject.SetActive(false);
        }

        private void Update()
        {
            if (!_active) return;

            _age += Time.deltaTime;
            if (_age >= lifetime)
            {
                DeactivatePooled();
                return;
            }

            if (!_homingTrailApplied && homingTrailColor.a > 0.01f && _trail != null)
            {
                _homingTrailApplied = true;
                _trail.time = Mathf.Max(_trail.time, 0.24f);
                _trail.startWidth = Mathf.Max(_trail.startWidth, 0.062f);
                _trail.startColor = homingTrailColor;
                _trail.endColor = new Color(homingTrailColor.r, homingTrailColor.g, homingTrailColor.b, 0f);
            }

            bool hasLiveHoming = homingTarget != null && homingTarget.IsAlive;
            if (hasLiveHoming)
            {
                // Soft curving homing arc toward marked bot chest — never teleports through walls!
                Vector3 aimPt = homingTarget.transform.position + Vector3.up * 0.62f;
                Vector3 toTarget = aimPt - transform.position;
                _velocity.y -= gravity * 0.18f * Time.deltaTime;
                if (toTarget.sqrMagnitude > 0.0004f)
                {
                    float curSpeed = Mathf.Max(speed * 0.85f, _velocity.magnitude);
                    float maxRad = Mathf.Deg2Rad * Mathf.Max(45f, homingTurnDegPerSec) * Time.deltaTime;
                    Vector3 curDir = _velocity.sqrMagnitude > 1e-6f ? _velocity.normalized : toTarget.normalized;
                    Vector3 newDir = Vector3.RotateTowards(curDir, toTarget.normalized, maxRad, 0f);
                    _velocity = newDir * curSpeed;
                }
            }
            else
            {
                _velocity.y -= gravity * Time.deltaTime;
            }

            Vector3 step = _velocity * Time.deltaTime;
            float dist = step.magnitude;

            // Check Water Surface Splash Intersection (Estero, Plaza '94 Fountain, Panaderia Poso!)
            if (dist > 0.0001f && BlendWaterZone.RaycastWaterSurface(transform.position, transform.position + step, out BlendWaterZone wz, out Vector3 waterHit))
            {
                float waterDist = Vector3.Distance(transform.position, waterHit);
                bool hitSolidBeforeWater = Physics.Raycast(transform.position, step / dist, out RaycastHit preHit, waterDist, hitMask, QueryTriggerInteraction.Ignore);
                if (!hitSolidBeforeWater)
                {
                    wz.TriggerProjectileSplash(waterHit, _charge01);
                    DeactivatePooled();
                    return;
                }
            }

            // Check direct Enemy -> Player capsule hit BEFORE wall raycast if player is closer!
            if (ownerTeam != 0 && dist > 0.0001f)
            {
                var player = Blend12HeroSwitcher.Instance != null ? Blend12HeroSwitcher.Instance.ActiveController : null;
                if (player != null && player.IsAlive)
                {
                    Vector3 pCenter = player.transform.position + Vector3.up * (player.IsCrouching || player.IsSliding ? 0.38f : 0.56f);
                    float segT = Mathf.Clamp01(Vector3.Dot(pCenter - transform.position, step) / Mathf.Max(1e-6f, step.sqrMagnitude));
                    Vector3 closest = transform.position + step * segT;
                    if ((pCenter - closest).sqrMagnitude <= 0.36f * 0.36f)
                    {
                        float hitDist = (closest - transform.position).magnitude;
                        bool wallFirst = hitDist > 0.05f && Physics.Raycast(transform.position, step / dist, out RaycastHit wPre, hitDist, (1 << 8) | (1 << 10), QueryTriggerInteraction.Ignore);
                        if (!wallFirst)
                        {
                            float dmg = overrideDamage > 0f ? overrideDamage : 12f;
                            Vector3 attackerPos = ignoreRoot != null ? ignoreRoot.position : (transform.position - step.normalized * 8f);
                            player.ApplyPlayerDamage(dmg, closest, attackerPos, ownerLabel, ownerHero);
                            SpawnHitFlash(closest, -step.normalized, 0.5f);
                            TiradorAudioSynth.PlayHitClack(closest, 0.45f);
                            DeactivatePooled();
                            return;
                        }
                    }
                }
            }

            if (dist > 0.0001f && Physics.Raycast(transform.position, step / dist, out RaycastHit hit, dist + 0.06f, hitMask, QueryTriggerInteraction.Ignore))
            {
                if (ignoreRoot != null && hit.collider != null && hit.collider.transform.IsChildOf(ignoreRoot))
                {
                    transform.position += step;
                    return;
                }
                var targetBot = hit.collider != null ? hit.collider.GetComponentInParent<BlendTargetBot>() : null;
                if (targetBot != null && targetBot.teamId == ownerTeam)
                {
                    // Pass cleanly through friendly teammates!
                    transform.position += step;
                    return;
                }

                transform.position = hit.point + hit.normal * 0.03f;
                SpawnHitFlash(hit.point, hit.normal, _charge01);
                if (targetBot != null)
                {
                    float dmg = overrideDamage > 0f ? overrideDamage : Mathf.Round(Mathf.Lerp(18f, 38f, _charge01));
                    targetBot.ApplyDamage(dmg, hit.point, step / dist, ownerTeam, ownerLabel, ownerHero);
                    var hitCb = onHitBotCallback;
                    hitCb?.Invoke(targetBot, dmg);
                }
                else if (hit.collider != null)
                {
                    var gadget = hit.collider.GetComponentInParent<IKalyeahBreakableGadget>();
                    if (gadget != null)
                    {
                        float gDmg = Mathf.Round(Mathf.Lerp(22f, 45f, _charge01));
                        gadget.TakeGadgetDamage(gDmg, hit.point);
                        SpawnPavementDustBurst(hit.point + hit.normal * 0.03f, Mathf.Lerp(0.14f, 0.22f, _charge01));
                    }
                    else
                    {
                        var shutter = hit.collider.GetComponentInParent<Branch.Gameplay.BranchDestructibleShutter>();
                        if (shutter != null && !shutter.IsDestroyed)
                        {
                            float sDmg = Mathf.Round(Mathf.Lerp(45f, 90f, _charge01));
                            bool wasIntact = !shutter.IsDestroyed;
                            shutter.ApplyDamage(sDmg, hit.point);
                            PlaytestHitmarker.Trigger(new Color(1.0f, 0.84f, 0.34f, 1f), wasIntact && shutter.IsDestroyed);
                        }
                    }
                }
                TiradorAudioSynth.PlayHitClack(hit.point, _charge01);
                DeactivatePooled();
                return;
            }

            // Proximity catch ONLY when raycast had clear air and homing stone grazed within 0.28m of the bot chest (prevents orbiting without phasing through walls!)
            if (hasLiveHoming && dist > 0.0001f)
            {
                Vector3 aimPt = homingTarget.transform.position + Vector3.up * 0.62f;
                Vector3 seg = step;
                float t = Mathf.Clamp01(Vector3.Dot(aimPt - transform.position, seg) / Mathf.Max(1e-6f, seg.sqrMagnitude));
                Vector3 closest = transform.position + seg * t;
                if ((aimPt - closest).sqrMagnitude <= 0.28f * 0.28f)
                {
                    Vector3 toChest = aimPt - transform.position;
                    float chestDist = toChest.magnitude;
                    bool blockedByWall = false;
                    if (chestDist > 0.02f && Physics.Raycast(transform.position, toChest / chestDist, out RaycastHit wallCheck, chestDist, hitMask, QueryTriggerInteraction.Ignore))
                    {
                        if (wallCheck.collider != null && wallCheck.collider.GetComponentInParent<BlendTargetBot>() != homingTarget)
                            blockedByWall = true;
                    }
                    if (!blockedByWall)
                    {
                        Vector3 hitDir = step / dist;
                        transform.position = closest;
                        SpawnHitFlash(closest, -hitDir, _charge01);
                        float dmg = overrideDamage > 0f ? overrideDamage : Mathf.Round(Mathf.Lerp(18f, 38f, _charge01));
                        var hitBot = homingTarget;
                        var hitCb = onHitBotCallback;
                        hitBot.ApplyDamage(dmg, closest, hitDir, ownerTeam, ownerLabel, ownerHero);
                        hitCb?.Invoke(hitBot, dmg);
                        TiradorAudioSynth.PlayHitClack(closest, _charge01);
                        DeactivatePooled();
                        return;
                    }
                }
            }

            transform.position += step;
            transform.Rotate(540f * Time.deltaTime, 320f * Time.deltaTime, 0f, Space.Self);
        }

        private static void SpawnHitFlash(Vector3 pos, Vector3 normal, float charge01)
        {
            EnsurePool();
            GameObject spark = _fxPool[_fxCursor];
            int slot = _fxCursor;
            _fxCursor = (_fxCursor + 1) % FX_POOL_SIZE;
            if (spark != null)
            {
                var r = spark.GetComponent<Renderer>();
                if (r != null) r.sharedMaterial = _hitSparkMat;
                spark.transform.position = pos + normal * 0.04f;
                spark.transform.localScale = Vector3.one * Mathf.Lerp(0.14f, 0.26f, charge01);
                spark.SetActive(true);
                _fxHideAt[slot] = Time.time + Mathf.Lerp(0.14f, 0.22f, charge01);
            }
        }
    }

    public static class TiradorAudioSynth
    {
        private const int SR = 22050;
        private static AudioClip _clipDrawTick;
        private static AudioClip _clipDrawReady;
        private static AudioClip _clipReleaseSnap;
        private static AudioClip _clipHitClack;
        private static AudioClip _clipStoneScoop;
        private static AudioClip _clipPouchLoad;

        private static void EnsureClips()
        {
            if (_clipReleaseSnap != null) return;
            _clipDrawTick    = BuildDrawTickClip();
            _clipDrawReady   = BuildDrawReadyClip();
            _clipReleaseSnap = BuildReleaseSnapClip();
            _clipHitClack    = BuildHitClackClip();
            _clipStoneScoop  = BuildStoneScoopClip();
            _clipPouchLoad   = BuildPouchLoadClip();
        }

        public static void PlayDrawTick(AudioSource src, float charge01)
        {
            if (src == null) return;
            EnsureClips();
            src.pitch = Mathf.Lerp(0.85f, 1.38f, charge01);
            src.PlayOneShot(_clipDrawTick, Mathf.Lerp(0.24f, 0.42f, charge01));
        }

        public static void PlayDrawReady(AudioSource src)
        {
            if (src == null) return;
            EnsureClips();
            src.pitch = 1.0f;
            src.PlayOneShot(_clipDrawReady, 0.36f);
        }

        public static void PlayReleaseSnap(AudioSource src, float charge01)
        {
            if (src == null) return;
            EnsureClips();
            src.pitch = Mathf.Lerp(0.92f, 1.28f, charge01);
            src.PlayOneShot(_clipReleaseSnap, Mathf.Lerp(0.55f, 0.92f, charge01));
        }

        public static void PlayHitClack(Vector3 pos, float charge01)
        {
            EnsureClips();
            AudioSource.PlayClipAtPoint(_clipHitClack, pos, Mathf.Lerp(0.32f, 0.62f, charge01));
        }

        public static void PlayStoneScoop(AudioSource src)
        {
            if (src == null) return;
            EnsureClips();
            src.pitch = Random.Range(0.94f, 1.08f);
            src.PlayOneShot(_clipStoneScoop, 0.58f);
        }

        public static void PlayPouchLoad(AudioSource src)
        {
            if (src == null) return;
            EnsureClips();
            src.pitch = 1.04f;
            src.PlayOneShot(_clipPouchLoad, 0.52f);
        }

        private static AudioClip BuildDrawTickClip()
        {
            int n = (int)(SR * 0.09f);
            float[] buf = new float[n];
            float phase = 0f;
            for (int i = 0; i < n; i++)
            {
                float t = (float)i / n;
                float env = Mathf.Sin(t * Mathf.PI) * Mathf.Exp(-t * 4.5f);
                float freq = Mathf.Lerp(170f, 320f, t);
                phase += 2f * Mathf.PI * freq / SR;
                buf[i] = (Mathf.Sin(phase) * 0.7f + Mathf.Sin(phase * 2.1f) * 0.3f) * env * 0.65f;
            }
            return MakeClip("SFX_Tirador_DrawTick", buf);
        }

        private static AudioClip BuildDrawReadyClip()
        {
            int n = (int)(SR * 0.14f);
            float[] buf = new float[n];
            for (int i = 0; i < n; i++)
            {
                float t = (float)i / SR;
                float u = (float)i / n;
                float env = Mathf.Exp(-u * 6.0f);
                buf[i] = (Mathf.Sin(2f * Mathf.PI * 880f * t) * 0.45f + Mathf.Sin(2f * Mathf.PI * 1320f * t) * 0.35f) * env * 0.45f;
            }
            return MakeClip("SFX_Tirador_DrawReady", buf);
        }

        private static AudioClip BuildReleaseSnapClip()
        {
            int n = (int)(SR * 0.20f);
            float[] buf = new float[n];
            float phase = 0f;
            uint seed = 0x1234ABCD;
            for (int i = 0; i < n; i++)
            {
                float t = (float)i / n;
                float freq = Mathf.Lerp(460f, 115f, Mathf.Pow(t, 0.45f));
                phase += 2f * Mathf.PI * freq / SR;
                float twang = Mathf.Sin(phase) * Mathf.Exp(-t * 9.0f);
                seed = seed * 1664525u + 1013904223u;
                float white = ((seed >> 9) / 8388608f) * 2f - 1f;
                float whipEnv = Mathf.Exp(-t * 28f);
                float pop = Mathf.Sin(2f * Mathf.PI * 1450f * (i / (float)SR)) * Mathf.Exp(-t * 36f);
                buf[i] = Mathf.Clamp((twang * 0.68f + white * whipEnv * 0.52f + pop * 0.35f), -0.98f, 0.98f);
            }
            return MakeClip("SFX_Tirador_ReleaseSnap", buf);
        }

        private static AudioClip BuildHitClackClip()
        {
            int n = (int)(SR * 0.11f);
            float[] buf = new float[n];
            uint seed = 0x77A1C0DE;
            for (int i = 0; i < n; i++)
            {
                float t = (float)i / n;
                float sec = (float)i / SR;
                seed = seed * 1664525u + 1013904223u;
                float white = ((seed >> 9) / 8388608f) * 2f - 1f;
                float clack = (Mathf.Sin(2f * Mathf.PI * 1850f * sec) * 0.45f
                             + Mathf.Sin(2f * Mathf.PI * 2720f * sec) * 0.35f
                             + white * 0.55f) * Mathf.Exp(-t * 22f);
                buf[i] = Mathf.Clamp(clack, -0.95f, 0.95f);
            }
            return MakeClip("SFX_Tirador_HitClack", buf);
        }

        private static AudioClip BuildStoneScoopClip()
        {
            int n = (int)(SR * 0.34f);
            float[] buf = new float[n];
            float[] tapStarts = { 0.00f, 0.055f, 0.115f, 0.195f };
            float[] tapFreqs  = { 1720f, 2240f, 1980f, 2510f };
            uint seed = 0x5104E5;
            for (int i = 0; i < n; i++)
            {
                float sec = (float)i / SR;
                seed = seed * 1664525u + 1013904223u;
                float white = ((seed >> 9) / 8388608f) * 2f - 1f;
                float acc = 0f;
                for (int k = 0; k < tapStarts.Length; k++)
                {
                    float dt = sec - tapStarts[k];
                    if (dt >= 0f && dt < 0.075f)
                        acc += (Mathf.Sin(2f * Mathf.PI * tapFreqs[k] * dt) * 0.55f + white * 0.35f) * Mathf.Exp(-dt * 68f);
                }
                buf[i] = Mathf.Clamp(acc * 0.75f, -0.95f, 0.95f);
            }
            return MakeClip("SFX_Tirador_StoneScoop", buf);
        }

        private static AudioClip BuildPouchLoadClip()
        {
            int n = (int)(SR * 0.14f);
            float[] buf = new float[n];
            float phase = 0f;
            for (int i = 0; i < n; i++)
            {
                float t = (float)i / n;
                float freq = Mathf.Lerp(260f, 520f, t);
                phase += 2f * Mathf.PI * freq / SR;
                buf[i] = Mathf.Sin(phase) * Mathf.Sin(t * Mathf.PI) * Mathf.Exp(-t * 6.5f) * 0.72f;
            }
            return MakeClip("SFX_Tirador_PouchLoad", buf);
        }

        private static AudioClip MakeClip(string name, float[] samples)
        {
            var clip = AudioClip.Create(name, samples.Length, 1, SR, false);
            clip.SetData(samples, 0);
            return clip;
        }
    }
}
