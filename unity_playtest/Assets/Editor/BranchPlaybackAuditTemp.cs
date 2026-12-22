using System;
using System.IO;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using UnityEditor;
using UnityEditor.SceneManagement;
using Kalyeah.Playtest;
[InitializeOnLoad]
public static class BranchPlaybackAuditTemp {
 static HashSet<string> seen=new HashSet<string>();
 static double begin, last; static int step=-1; static MonoBehaviour skill;
 static string output=>Path.GetFullPath("../BRANCH_asset_audit/playback.tsv");
 static BranchPlaybackAuditTemp(){ EditorApplication.update+=Tick; }
 public static void Start(){
  File.WriteAllText(output,"hero_slot\tkind\tobject\tasset\tsubasset\n");
  EditorSceneManager.OpenScene("Assets/Scenes/BRANCH_Playtest.unity");
  SessionState.SetBool("branchAuditRun",true);EditorApplication.isPlaying=true;
 }
 static void Tick(){
 if(!SessionState.GetBool("branchAuditRun",false)||!EditorApplication.isPlaying||!Application.isPlaying)return;
 var sw=UnityEngine.Object.FindFirstObjectByType<Blend12HeroSwitcher>(); if(sw==null)return;
 double now=EditorApplication.timeSinceStartup;
 if(begin==0)begin=now;
 int phase=(int)((now-begin)/0.85);int trial=phase/6;
 if(trial>=36){ SessionState.SetBool("branchAuditRun",false);File.AppendAllText(output,"complete\n");EditorApplication.Exit(0);return;}
 int hero=trial/3,slot=trial%3+1;
 if(phase!=step){step=phase;
 if(phase%6==0){sw.SetHero((YoungstarHeroId)hero);skill=UnityEngine.Object.FindObjectsByType<MonoBehaviour>(FindObjectsSortMode.None).FirstOrDefault(x=>x&&x.isActiveAndEnabled&&x.GetType().Name==((YoungstarHeroId)hero).ToString().Split('_').Last()+"SkillController"); if(skill==null)skill=sw.GetComponentsInChildren<MonoBehaviour>().FirstOrDefault(x=>x&&x.isActiveAndEnabled&&x.GetType().Name.EndsWith("SkillController")); }
 if(skill!=null){if(phase%6==1)skill.SendMessage("TriggerSkillSlot",slot,SendMessageOptions.DontRequireReceiver);if(phase%6==2||phase%6==4)skill.SendMessage("FireEquippedSkillPrimary",SendMessageOptions.DontRequireReceiver);}
 }
 if(now-last<.07)return;last=now;
 string tag=((YoungstarHeroId)hero)+"_"+slot;
 foreach(var a in UnityEngine.Object.FindObjectsByType<Animator>(FindObjectsSortMode.None)){
 if(!a.isActiveAndEnabled||!a.runtimeAnimatorController)continue;
 for(int l=0;l<a.layerCount;l++)if(l==0||a.GetLayerWeight(l)>.001f)
 foreach(var c in a.GetCurrentAnimatorClipInfo(l).Concat(a.GetNextAnimatorClipInfo(l)))if(c.weight>.001f)Record(tag,"clip",a.name,c.clip);}
 foreach(var f in UnityEngine.Object.FindObjectsByType<MeshFilter>(FindObjectsSortMode.None)){
 var rend=f.GetComponent<Renderer>();if(rend&&rend.enabled&&f.sharedMesh)Record(tag,"enabled_mesh",f.name,f.sharedMesh);}
 }
 static void Record(string tag,string kind,string obj,UnityEngine.Object asset){
 string path=AssetDatabase.GetAssetPath(asset); if(path.Contains("/Maps/")||path.Contains("/Maps.")||obj.StartsWith("CellBatch")||obj.StartsWith("CamMesh"))return;
 string row=tag+"\t"+kind+"\t"+obj+"\t"+path+"\t"+asset.name;if(seen.Add(row))File.AppendAllText(output,row+"\n");}
}
