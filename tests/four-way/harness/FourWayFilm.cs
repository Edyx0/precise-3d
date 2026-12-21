using System;
using System.Collections;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Threading.Tasks;
using NUnit.Framework;
using UnityEngine;
using UnityEngine.AI;
using UnityEngine.Animations;
using UnityEngine.Playables;
using UnityEngine.TestTools;
using WinningNumbers.Restart.Motion;

namespace WinningNumbers.Tests
{
    /// <summary>One body, one route (five metres, a quarter turn, three metres), four ways of moving it, side by side.
    /// Record: plays the route twice and writes every bone of every picture: "none" (the raw walk and idle clips on a plain Animator, the body pushed
    /// along the route at the same pace, turned on the spot) and "mine" (MotionActor as it stands). Motion Ground then bakes its repair into copies of
    /// both outside Unity ("motion", "both"). Film: plays the four records back on four floors under the same camera and measures them alike.
    /// Files in Documentation/Evidence/_runs/four-way. Test only: nothing here is used by the game.</summary>
    public sealed class FourWayFilm
    {
        const int Fps = 60, W = 960, H = 1080;
        static readonly Vector3 A = new Vector3(0f, 0f, 0f), B = new Vector3(0f, 0f, 5f), C = new Vector3(3f, 0f, 5f);
        static readonly string[] Names = { "none", "motion", "tuned", "mine", "both" };
        static string Folder => Path.GetFullPath(Path.Combine(Application.dataPath, "..")) + "/Documentation/Evidence/_runs/" + UnityEditor.SessionState.GetString("WN_FOURWAY", "four-way");
        static string F(float v) => v.ToString("F6", CultureInfo.InvariantCulture);

        [TearDown] public void After() => Time.captureFramerate = 0;

        static void Ground(Vector3 at)
        {
            var floor = GameObject.CreatePrimitive(PrimitiveType.Plane); floor.transform.position = at + new Vector3(1.5f, 0f, 2.5f); floor.transform.localScale = new Vector3(3f, 1f, 3f);
            var paper = new Material(Shader.Find("Universal Render Pipeline/Lit")); paper.SetColor("_BaseColor", Color.white); paper.SetFloat("_Smoothness", 0f); floor.GetComponent<Renderer>().sharedMaterial = paper;
            // Half-metre squares: on a plain floor a sliding foot cannot be told from a standing one.
            var squares = new Texture2D(2, 2, TextureFormat.RGB24, false) { filterMode = FilterMode.Point, wrapMode = TextureWrapMode.Repeat };
            Color light = new Color(.88f, .88f, .86f), dark = new Color(.70f, .71f, .72f); squares.SetPixels(new[] { light, dark, dark, light }); squares.Apply();
            paper.SetTexture("_BaseMap", squares); paper.SetTextureScale("_BaseMap", new Vector2(30f, 30f));
        }

        static void Sun()
        {
            var sun = new GameObject("sun").AddComponent<Light>(); sun.type = LightType.Directional; sun.intensity = 1f; sun.shadows = LightShadows.Soft; sun.shadowStrength = .7f; sun.transform.rotation = Quaternion.Euler(52f, 215f, 0f);
            RenderSettings.ambientMode = UnityEngine.Rendering.AmbientMode.Flat; RenderSettings.ambientLight = new Color(.55f, .55f, .55f);
        }

        static string PathOf(Transform t, Transform root) => t == root ? "" : (t.parent == root ? t.name : PathOf(t.parent, root) + "/" + t.name);

        sealed class Tape
        {
            readonly StreamWriter file; readonly Transform[] bones; int f;
            public Tape(string path, Transform root, Transform[] bones) { this.bones = bones; file = new StreamWriter(path); file.WriteLine("f,state," + string.Join(",", bones.Select(b => "[" + PathOf(b, root) + "]"))); }
            public void Write(string state)
            {
                var row = new List<string>(bones.Length * 7 + 2) { f++.ToString(), state };
                foreach (var b in bones) { Vector3 p = b.localPosition; Quaternion q = b.localRotation; row.Add(F(p.x)); row.Add(F(p.y)); row.Add(F(p.z)); row.Add(F(q.x)); row.Add(F(q.y)); row.Add(F(q.z)); row.Add(F(q.w)); }
                file.WriteLine(string.Join(",", row));
            }
            public void Close() => file.Dispose();
        }

        [UnityTest, Timeout(10 * 60 * 1000)] public IEnumerator Record()
        {
            AudioListener.volume = 0; LogAssert.ignoreFailingMessages = true; Directory.CreateDirectory(Folder);
            Ground(Vector3.zero); Sun(); Physics.SyncTransforms();
            var sources = new List<NavMeshBuildSource>(); var bounds = new Bounds(Vector3.up, new Vector3(40f, 4f, 40f)); NavMeshBuilder.CollectSources(bounds, ~0, NavMeshCollectGeometry.PhysicsColliders, 0, new List<NavMeshBuildMarkup>(), sources);
            var s = NavMesh.GetSettingsByID(0); s.agentRadius = .3f; s.agentHeight = 1.7f; s.agentClimb = .12f; var mesh = NavMesh.AddNavMeshData(NavMeshBuilder.BuildNavMeshData(s, sources, bounds, Vector3.zero, Quaternion.identity));
            var prefab = Resources.Load<GameObject>("Motion/" + UnityEditor.SessionState.GetString("WN_FOURWAY_WHO", "CAL")); var late = new WaitForEndOfFrame();

            // Mine: MotionActor walks the route by itself.
            var body = UnityEngine.Object.Instantiate(prefab).GetComponent<MotionActor>(); body.floorY = 0f; yield return null; body.ResetAt(A, 0f); yield return null; yield return null;
            var bones = body.GetComponentsInChildren<Transform>(true); var tape = new Tape(Folder + "/mine.csv", body.transform, bones);
            Time.captureFramerate = Fps; bool done = false; var pace = new List<float>(); Vector3 last = body.transform.position;
            body.StartCoroutine(Mine(body, () => done = true));
            for (int f = 0; !done && f < 60 * Fps; f++)
            {
                yield return late; tape.Write(body.State);
                if (body.State == "walk") pace.Add((body.transform.position - last).magnitude * Fps);
                last = body.transform.position; yield return null;
            }
            tape.Close(); string failure = body.Failure; UnityEngine.Object.Destroy(body.gameObject); yield return null;
            pace.Sort(); float speed = pace.Count > 0 ? pace[pace.Count / 2] : 1.2f; File.WriteAllText(Folder + "/record.txt", FormattableString.Invariant($"mine cruise {speed:F3} m/s, failure '{failure}'\n"));

            // None: the raw clips on a plain Animator, the body pushed along the same route at that pace.
            var plain = UnityEngine.Object.Instantiate(prefab); var actor = plain.GetComponent<MotionActor>(); var anim = plain.GetComponentInChildren<Animator>();
            var clips = anim.runtimeAnimatorController.animationClips; AnimationClip walk = clips.First(c => c.name == "Walking-2"), idle = clips.First(c => c.name == "Breathing Idle");
            UnityEngine.Object.DestroyImmediate(actor); anim.runtimeAnimatorController = null; anim.applyRootMotion = false; plain.transform.SetPositionAndRotation(A, Quaternion.identity);
            var graph = PlayableGraph.Create("none"); graph.SetTimeUpdateMode(DirectorUpdateMode.GameTime); var mix = AnimationMixerPlayable.Create(graph, 2);
            graph.Connect(AnimationClipPlayable.Create(graph, idle), 0, mix, 0); graph.Connect(AnimationClipPlayable.Create(graph, walk), 0, mix, 1); mix.SetInputWeight(0, 1f); mix.SetInputWeight(1, 0f);
            AnimationPlayableOutput.Create(graph, "none", anim).SetSourcePlayable(mix); graph.Play(); yield return null; yield return null;
            var all = plain.GetComponentsInChildren<Transform>(true); tape = new Tape(Folder + "/none.csv", plain.transform, all); done = false; string state = "idle";
            var runner = plain.AddComponent<Runner>(); runner.StartCoroutine(None(plain.transform, mix, speed, v => state = v, () => done = true));
            for (int f = 0; !done && f < 60 * Fps; f++) { yield return late; tape.Write(state); yield return null; }
            tape.Close(); graph.Destroy(); Time.captureFramerate = 0; mesh.Remove();
            File.AppendAllText(Folder + "/record.txt", FormattableString.Invariant($"clips: walk '{walk.name}' {walk.length:F3} s at {walk.averageSpeed.z:F3} m/s, idle '{idle.name}'\ndone\n"));
        }
        sealed class Runner : MonoBehaviour { public Action Late; void LateUpdate() => Late?.Invoke(); }

        // ---------- states: walk up, stop, turn round, sit, get up, walk off ----------

        const float SeatBack = 4f;
        static void SeatBox(Vector3 at, float depth, float height)
        {
            // The sitter faces -Z: a slab on a base set back, so the toes have room under the front edge.
            foreach (var (size, centre) in new[] { (new Vector3(.62f, .08f, depth), new Vector3(0f, height - .04f, SeatBack - depth * .5f)), (new Vector3(.5f, height - .08f, depth - .15f), new Vector3(0f, (height - .08f) * .5f, SeatBack - (depth - .15f) * .5f)) })
            {
                var box = GameObject.CreatePrimitive(PrimitiveType.Cube); UnityEngine.Object.Destroy(box.GetComponent<Collider>()); box.transform.localScale = size; box.transform.position = at + centre;
                var paint = new Material(Shader.Find("Universal Render Pipeline/Lit")); paint.SetColor("_BaseColor", new Color(.55f, .6f, .66f)); paint.SetFloat("_Smoothness", .1f); box.GetComponent<Renderer>().sharedMaterial = paint;
            }
        }

        [UnityTest, Timeout(10 * 60 * 1000)] public IEnumerator RecordStates()
        {
            AudioListener.volume = 0; LogAssert.ignoreFailingMessages = true; Directory.CreateDirectory(Folder);
            Ground(Vector3.zero); Sun(); Physics.SyncTransforms();
            var sources = new List<NavMeshBuildSource>(); var bounds = new Bounds(Vector3.up, new Vector3(40f, 4f, 40f)); NavMeshBuilder.CollectSources(bounds, ~0, NavMeshCollectGeometry.PhysicsColliders, 0, new List<NavMeshBuildMarkup>(), sources);
            var s = NavMesh.GetSettingsByID(0); s.agentRadius = .3f; s.agentHeight = 1.7f; s.agentClimb = .12f; s.overrideVoxelSize = true; s.voxelSize = .04f; var mesh = NavMesh.AddNavMeshData(NavMeshBuilder.BuildNavMeshData(s, sources, bounds, Vector3.zero, Quaternion.identity));
            var prefab = Resources.Load<GameObject>("Motion/" + UnityEditor.SessionState.GetString("WN_FOURWAY_WHO", "CAL")); var late = new WaitForEndOfFrame(); Vector3 end = new Vector3(0f, 0f, .5f);

            // After: MotionActor does all of it.
            var body = UnityEngine.Object.Instantiate(prefab).GetComponent<MotionActor>(); body.floorY = 0f; yield return null; body.ResetAt(A, 0f); yield return null; yield return null;
            var place = new GameObject("seat").AddComponent<SeatMark>(); place.depth = body.seatDepth + .04f; place.transform.SetPositionAndRotation(new Vector3(0f, body.seatY, SeatBack), Quaternion.Euler(0f, 180f, 0f));
            SeatBox(Vector3.zero, place.depth, body.seatY); Vector3 stand = place.StandPoint(body);
            File.WriteAllText(Folder + "/seat.txt", FormattableString.Invariant($"{place.depth:F4},{body.seatY:F4}"));
            var tape = new Tape(Folder + "/mine.csv", body.transform, body.GetComponentsInChildren<Transform>(true));
            Time.captureFramerate = Fps; bool done = false; string phase = "";
            body.StartCoroutine(MineStates(body, place, end, v => phase = v, () => done = true));
            for (int f = 0; !done && f < 90 * Fps; f++) { yield return late; tape.Write(phase + ":" + body.State); yield return null; }
            tape.Close(); string failure = body.Failure; UnityEngine.Object.Destroy(body.gameObject); yield return null;

            // Before: the usual way. One clip per state, a quarter-second cross-fade when the state changes, the body pulled onto its mark.
            var plain = UnityEngine.Object.Instantiate(prefab); var actor = plain.GetComponent<MotionActor>(); var anim = plain.GetComponentInChildren<Animator>();
            var clips = anim.runtimeAnimatorController.animationClips.Distinct().ToArray();
            AnimationClip Pick(params string[] names) { foreach (var n in names) { var c = clips.FirstOrDefault(x => x.name == n); if (c != null) return c; } foreach (var n in names) { var c = clips.FirstOrDefault(x => x.name.Contains(n)); if (c != null) return c; } return null; }
            var use = new[] { Pick("Breathing Idle"), Pick("Walking-2"), Pick("Right Turn"), Pick("Stand To Sit", "Sitting Down", "Sit Down"), Pick(UnityEditor.SessionState.GetString("WN_FOURWAY_SEATED", "Sitting-2")), Pick("Sit To Stand", "Standing Up", "Stand Up") };
            File.WriteAllText(Folder + "/record.txt", FormattableString.Invariant($"after failure '{failure}', stand point {stand:F3}\nall clips: {string.Join(" | ", clips.Select(c => c.name))}\nbefore uses: {string.Join(" | ", use.Select(c => c == null ? "MISSING" : c.name + " " + c.length.ToString("F2", CultureInfo.InvariantCulture)))}\n"));
            Assert.IsTrue(use.All(c => c != null), "a clip for the plain take is missing");
            UnityEngine.Object.DestroyImmediate(actor); plain.transform.SetPositionAndRotation(A, Quaternion.identity);
            // Unity's own Animator, one state per clip, root motion on: nothing of ours between the clips and the body.
            var states = new UnityEditor.Animations.AnimatorController(); states.AddLayer("Base"); var machine = states.layers[0].stateMachine;
            for (int i = 0; i < use.Length; i++) machine.AddState(StateNames[i]).motion = use[i];
            anim.runtimeAnimatorController = states; anim.applyRootMotion = true; anim.Play(StateNames[0], 0, 0f); yield return null; yield return null;
            tape = new Tape(Folder + "/none.csv", plain.transform, plain.GetComponentsInChildren<Transform>(true)); done = false; phase = "idle";
            var runner = plain.AddComponent<Runner>(); runner.StartCoroutine(PlainStates(plain.transform, anim, use, stand, end, v => phase = v, () => done = true));
            for (int f = 0; !done && f < 90 * Fps; f++) { yield return late; tape.Write(phase); yield return null; }
            tape.Close(); Time.captureFramerate = 0; mesh.Remove(); File.AppendAllText(Folder + "/record.txt", "done\n");
        }

        static IEnumerator MineStates(MotionActor body, SeatMark seat, Vector3 end, Action<string> phase, Action done)
        {
            phase("idle"); yield return new WaitForSeconds(.5f);
            phase("sit"); yield return body.SitOn(seat);
            phase("seated"); yield return new WaitForSeconds(1.5f);
            phase("stand"); yield return body.StandUp();
            phase("leave"); yield return body.WalkTo(end, 180f, 40f, false);
            phase("end"); yield return new WaitForSeconds(.7f); done();
        }

        static readonly string[] StateNames = { "Idle", "Walk", "Turn", "SitDown", "Seated", "StandUp" };
        static IEnumerator PlainStates(Transform body, Animator anim, AnimationClip[] use, Vector3 stand, Vector3 end, Action<string> phase, Action done)
        {
            // Tuned by hand, as a careful programmer would without a movement system: steer the walk at its mark, start the stop early by the distance the
            // fade-out still travels, give the walk's fades 0.4 s, and at the three joins where the clips hold the hips in different places (sit to seated,
            // seated to stand up, stand up to walk) shift the root by that gap during the fade. Four numbers, measured for each body.
            float stopAhead = UnityEditor.SessionState.GetFloat("WN_FOURWAY_STOP", 0f), sitBack = UnityEditor.SessionState.GetFloat("WN_FOURWAY_SITBACK", 0f); bool tuned = stopAhead > 0f;
            // The root follows the fade itself (the Animator's own transition time, read after it has moved the pose), so the hips stay where they are.
            IEnumerator Shift(int next, Vector3 by, float fade = .25f)
            {
                float given = 0f; bool begun = false; var runner = body.GetComponent<Runner>();
                anim.CrossFadeInFixedTime(StateNames[next], fade, 0, 0f);
                runner.Late = () => { bool fading = anim.IsInTransition(0); begun |= fading; float k = fading ? anim.GetAnimatorTransitionInfo(0).normalizedTime : begun ? 1f : 0f; body.position += by * (k - given); given = k; };
                for (float t = 0; t < fade || given < 1f; t += Time.deltaTime) { yield return null; if (t > 1f) break; }
                yield return null; runner.Late = null;
            }
            IEnumerator To(int next) { anim.CrossFadeInFixedTime(StateNames[next], .25f, 0, 0f); for (float t = 0; t < .25f; t += Time.deltaTime) yield return null; }
            bool Playing(int clip, out float seconds) { var info = anim.GetCurrentAnimatorStateInfo(0); seconds = info.normalizedTime * use[clip].length; return info.IsName(StateNames[clip]); }
            IEnumerator Until(int clip) { while (!(Playing(clip, out float at) && at >= use[clip].length - .05f)) yield return null; }
            IEnumerator Walk(Vector3 to, Vector3 by = default)
            {
                if (tuned) yield return Shift(1, by, .4f); else yield return To(1);
                Vector3 Left() { var d = to - body.position; d.y = 0f; return d; }
                while (Left().magnitude > (tuned ? stopAhead : .12f) && Vector3.Dot(Left(), body.forward) > 0f)
                {
                    if (tuned && Left().magnitude > .4f) body.rotation = Quaternion.RotateTowards(body.rotation, Quaternion.LookRotation(Left()), 90f * Time.deltaTime);
                    yield return null;
                }
                if (tuned) yield return Shift(0, Vector3.zero, .4f); else yield return To(0);
            }
            for (float t = 0; t < .5f; t += Time.deltaTime) yield return null;
            phase("walk"); yield return Walk(stand);
            // Pulled onto the mark, as a game does that needs him exactly there for the next clip.
            phase("snap"); Vector3 was = body.position; for (float t = 0; t < .3f; t += Time.deltaTime) { body.position = Vector3.Lerp(was, stand, Mathf.Clamp01((t + Time.deltaTime) / .3f)); yield return null; }
            phase("turn"); float yaw = body.eulerAngles.y; yield return To(2);
            while (Mathf.Abs(Mathf.DeltaAngle(yaw, body.eulerAngles.y)) < 175f && !(Playing(2, out float turned) && turned >= use[2].length - .05f)) yield return null;
            phase("sit"); Quaternion had = body.rotation, want = Quaternion.Euler(0f, 180f, 0f); yield return To(3);
            for (float t = 0; t < .2f; t += Time.deltaTime) { body.rotation = Quaternion.Slerp(had, want, Mathf.Clamp01((t + Time.deltaTime) / .2f)); yield return null; }
            yield return Until(3);
            phase("seated"); yield return Shift(4, tuned ? -body.forward * sitBack : Vector3.zero); for (float t = 0; t < 1.5f; t += Time.deltaTime) yield return null;
            float standBack = UnityEditor.SessionState.GetFloat("WN_FOURWAY_STANDBACK", 0f), leaveOn = UnityEditor.SessionState.GetFloat("WN_FOURWAY_LEAVE", 0f);
            phase("stand"); yield return Shift(5, tuned ? -body.forward * standBack : Vector3.zero); yield return Until(5);
            phase("leave"); yield return Walk(end, tuned ? body.forward * leaveOn : Vector3.zero);
            phase("end"); for (float t = 0; t < .7f; t += Time.deltaTime) yield return null; done();
        }

        static IEnumerator Mine(MotionActor body, Action end)
        {
            yield return new WaitForSeconds(.5f);
            yield return body.WalkTo(B, 0f, 40f, false);
            yield return new WaitForSeconds(.3f);
            yield return body.WalkTo(C, 90f, 40f, false);
            yield return new WaitForSeconds(.7f); end();
        }

        // What a game does with no movement system: fade the walk in, slide the body along at a fixed pace, fade it out, spin on the spot.
        static IEnumerator None(Transform body, AnimationMixerPlayable mix, float speed, Action<string> state, Action end)
        {
            float w = 0f; void Mix(float to) { w = Mathf.MoveTowards(w, to, Time.deltaTime / .25f); mix.SetInputWeight(0, 1f - w); mix.SetInputWeight(1, w); }
            IEnumerator Go(Vector3 to)
            {
                state("walk");
                while ((to - body.position).magnitude > .001f) { Mix(1f); body.position = Vector3.MoveTowards(body.position, to, speed * Time.deltaTime); yield return null; }
                state("idle"); while (w > 0f) { Mix(0f); yield return null; }
            }
            for (float t = 0; t < .5f; t += Time.deltaTime) yield return null;
            yield return Go(B);
            for (float t = 0; t < .3f; t += Time.deltaTime) yield return null;
            state("turn"); for (float t = 0; t < .6f; t += Time.deltaTime) { body.rotation = Quaternion.Euler(0f, Mathf.Min(90f, 150f * (t + Time.deltaTime)), 0f); yield return null; }
            body.rotation = Quaternion.Euler(0f, 90f, 0f);
            yield return Go(C);
            state("idle"); for (float t = 0; t < .7f; t += Time.deltaTime) yield return null; end();
        }

        sealed class Take
        {
            public string name; public Vector3 at; public Transform root; public Transform[] bones; public float[][] rows; public Vector3[] way; public Camera eye; public Animator anim;
            public readonly GameObject[] mark = new GameObject[2];
            // A red disc where the ball of each foot comes down, taken away when the foot lifts: a foot that slides leaves its disc behind.
            public void Marks(Material red)
            {
                for (int i = 0; i < 2; i++)
                {
                    var toe = anim.GetBoneTransform(i == 0 ? HumanBodyBones.LeftToes : HumanBodyBones.RightToes).position; bool down = toe.y - at.y < .032f;
                    if (down && mark[i] == null)
                    {
                        var disc = GameObject.CreatePrimitive(PrimitiveType.Cylinder); UnityEngine.Object.Destroy(disc.GetComponent<Collider>()); disc.transform.localScale = new Vector3(.075f, .0015f, .075f);
                        disc.transform.position = new Vector3(toe.x, at.y + .002f, toe.z); disc.GetComponent<Renderer>().sharedMaterial = red; disc.GetComponent<Renderer>().shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off; mark[i] = disc;
                    }
                    else if (!down && mark[i] != null) { UnityEngine.Object.Destroy(mark[i]); mark[i] = null; }
                }
            }
            public void Clear() { for (int i = 0; i < 2; i++) if (mark[i] != null) { UnityEngine.Object.Destroy(mark[i]); mark[i] = null; } }
            public void Pose(int f)
            {
                var r = rows[Mathf.Min(f, rows.Length - 1)];
                for (int i = 0; i < bones.Length; i++) { if (bones[i] == null) continue; int k = i * 7; var p = new Vector3(r[k], r[k + 1], r[k + 2]); if (i == 0) p += at; bones[i].localPosition = p; bones[i].localRotation = new Quaternion(r[k + 3], r[k + 4], r[k + 5], r[k + 6]); }
            }
        }

        [UnityTest, Timeout(30 * 60 * 1000)] public IEnumerator Film()
        {
            AudioListener.volume = 0; LogAssert.ignoreFailingMessages = true; Sun();
            var prefab = Resources.Load<GameObject>("Motion/" + UnityEditor.SessionState.GetString("WN_FOURWAY_WHO", "CAL")); var takes = new List<Take>();
            for (int n = 0; n < Names.Length; n++)
            {
                string file = Folder + "/" + Names[n] + ".csv"; if (!File.Exists(file)) continue;
                var lines = File.ReadAllLines(file); var paths = lines[0].Split(',').Skip(2).Select(h => h.Trim('[', ']')).ToArray();
                var take = new Take { name = Names[n], at = new Vector3(60f * n, 0f, 0f) }; Ground(take.at);
                if (File.Exists(Folder + "/seat.txt")) { var v = File.ReadAllText(Folder + "/seat.txt").Split(',').Select(x => float.Parse(x, CultureInfo.InvariantCulture)).ToArray(); SeatBox(take.at, v[0], v[1]); }
                var body = UnityEngine.Object.Instantiate(prefab); UnityEngine.Object.DestroyImmediate(body.GetComponent<MotionActor>()); take.anim = body.GetComponentInChildren<Animator>(); take.anim.enabled = false; take.root = body.transform;
                take.bones = paths.Select(p => p == "" ? body.transform : body.transform.Find(p)).ToArray();
                take.rows = lines.Skip(1).Where(l => l.Length > 0).Select(l => l.Split(',').Skip(2).Select(v => float.Parse(v, CultureInfo.InvariantCulture)).ToArray()).ToArray();
                // The camera's way: where the body goes with its steps taken out (half a second of smoothing), so the camera does not rock with them.
                int count = take.rows.Length, reach = Fps * 3 / 2; take.way = new Vector3[count];
                Vector3 Root(int i) { var r = take.rows[Mathf.Clamp(i, 0, count - 1)]; return new Vector3(r[0], 0f, r[2]); }
                for (int i = 0; i < count; i++) { var sum = Vector3.zero; float total = 0f; for (int k = -reach; k <= reach; k++) { float w = Mathf.Exp(-.5f * k * k / (.5f * Fps * .5f * Fps)); sum += Root(i + k) * w; total += w; } take.way[i] = sum / total; }
                var eye = new GameObject("eye " + take.name).AddComponent<Camera>(); eye.fieldOfView = 30f; eye.enabled = false; eye.clearFlags = CameraClearFlags.SolidColor; eye.backgroundColor = new Color(.93f, .93f, .92f); take.eye = eye; takes.Add(take);
            }
            Assert.IsNotEmpty(takes); int frames = takes.Max(t => t.rows.Length);
            var paper = new RenderTexture(W, H, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB) { antiAliasing = 4 }; var sheet = new Texture2D(W, H, TextureFormat.RGB24, false); var work = new List<Task>(); var late = new WaitForEndOfFrame();
            Time.captureFramerate = Fps;
            var red = new Material(Shader.Find("Universal Render Pipeline/Unlit")); red.SetColor("_BaseColor", new Color(.86f, .16f, .12f));
            foreach (var shot in new[] { "body", "feet" })
            {
                foreach (var t in takes) t.Clear();
                var traces = takes.ToDictionary(t => t, t => shot == "body" ? new StreamWriter(Folder + "/trace_" + t.name + ".csv") : null);
                foreach (var t in traces.Values) t?.WriteLine("t,hips_x,hips_y,hips_z,head_x,head_y,head_z,footL_x,footL_y,footL_z,footR_x,footR_y,footR_z,toeL_x,toeL_y,toeL_z,toeR_x,toeR_y,toeR_z,kneeL,kneeR");
                foreach (var t in takes) Directory.CreateDirectory(Folder + "/" + shot + "_" + t.name);
                for (int f = 0; f < frames; f++)
                {
                    foreach (var t in takes) { t.Pose(f); t.Marks(red); }
                    yield return late;
                    foreach (var t in takes)
                    {
                        t.Pose(f);
                        var c = t.at + t.way[Mathf.Min(f, t.way.Length - 1)];
                        // The same fixed bearing for all four: from the front right, so both the long leg and the short leg of the route are seen from the side and the front in turn.
                        float side = File.Exists(Folder + "/seat.txt") ? -1f : 1f;
                        Vector3 from = shot == "body" ? c + new Vector3(3.3f, 1.2f, 3.6f * side) : c + new Vector3(2.1f, .3f, .7f * side), look = shot == "body" ? c + Vector3.up * .8f : c + Vector3.up * .16f;
                        t.eye.fieldOfView = shot == "body" ? 30f : 26f; t.eye.transform.SetPositionAndRotation(from, Quaternion.LookRotation(look - from));
                        t.eye.targetTexture = paper; t.eye.Render(); RenderTexture.active = paper; sheet.ReadPixels(new Rect(0, 0, W, H), 0, 0, false); RenderTexture.active = null;
                        var raw = sheet.GetRawTextureData(); var format = sheet.graphicsFormat; string file = $"{Folder}/{shot}_{t.name}/{f:D5}.jpg"; work.Add(Task.Run(() => File.WriteAllBytes(file, ImageConversion.EncodeArrayToJPG(raw, format, (uint)W, (uint)H, 0, 92))));
                        if (work.Count > 12) { Task.WaitAny(work.ToArray()); work.RemoveAll(x => x.IsCompleted); }
                        if (traces[t] != null && f < t.rows.Length)
                        {
                            Vector3 P(HumanBodyBones b) => t.anim.GetBoneTransform(b).position - t.at;
                            float Knee(HumanBodyBones a, HumanBodyBones k, HumanBodyBones e) => Vector3.Angle(P(k) - P(a), P(e) - P(k));
                            var v = new[] { P(HumanBodyBones.Hips), P(HumanBodyBones.Head), P(HumanBodyBones.LeftFoot), P(HumanBodyBones.RightFoot), P(HumanBodyBones.LeftToes), P(HumanBodyBones.RightToes) };
                            traces[t].WriteLine(F(f / (float)Fps) + "," + string.Join(",", v.SelectMany(p => new[] { F(p.x), F(p.y), F(p.z) })) + "," + F(Knee(HumanBodyBones.LeftUpperLeg, HumanBodyBones.LeftLowerLeg, HumanBodyBones.LeftFoot)) + "," + F(Knee(HumanBodyBones.RightUpperLeg, HumanBodyBones.RightLowerLeg, HumanBodyBones.RightFoot)));
                        }
                    }
                    yield return null;
                }
                foreach (var t in traces.Values) t?.Dispose();
            }
            Task.WaitAll(work.ToArray()); Time.captureFramerate = 0; File.WriteAllText(Folder + "/film.txt", "done " + string.Join(" ", takes.Select(t => t.name + ":" + t.rows.Length)) + "\n");
        }
    }
}
