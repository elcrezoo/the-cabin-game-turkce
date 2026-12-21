using System;using System.IO;using System.Drawing;using System.Diagnostics;using System.Reflection;using System.Text.RegularExpressions;using System.Windows.Forms;using System.Collections.Generic;using Microsoft.Win32;
[assembly:AssemblyTitle("the cabin game Türkçe Çeviri Kurulumu")][assembly:AssemblyCompany("Elcrezo")][assembly:AssemblyVersion("1.0.0.0")]
static class P{
 const string C="the_cabin_game\\Content\\";
 static readonly string[,] F={{"loc",C+"Localization\\Game\\en\\Game.locres"},{"loc",C+"Localization\\Game\\tr\\Game.locres"},{"pak",C+"Paks\\zz_turkce_P.pak"}};
 static bool Valid(string d){return !string.IsNullOrEmpty(d)&&File.Exists(Path.Combine(d,C+"Paks\\the_cabin_game-Windows.pak"));}
 static string Find(){
  var roots=new List<string>();
  foreach(var k in new[]{"HKEY_CURRENT_USER\\Software\\Valve\\Steam|SteamPath","HKEY_LOCAL_MACHINE\\SOFTWARE\\WOW6432Node\\Valve\\Steam|InstallPath"}){
   var a=k.Split('|');var v=Registry.GetValue(a[0],a[1],null) as string;if(!string.IsNullOrEmpty(v))roots.Add(v.Replace('/','\\'));}
  foreach(var r in roots.ToArray()){try{foreach(Match m in Regex.Matches(File.ReadAllText(Path.Combine(r,"steamapps\\libraryfolders.vdf")),"\"path\"\\s+\"([^\"]+)\""))roots.Add(m.Groups[1].Value.Replace("\\\\","\\"));}catch(Exception){}}
  foreach(var r in roots){try{var d=Path.Combine(r,"steamapps\\common\\the cabin game");if(Valid(d))return d;}catch(ArgumentException){}}
  return "";}
 static bool Running(){return Process.GetProcessesByName("the_cabin_game-Win64-Shipping").Length>0;}
 static byte[] Res(string n){using(var s=Assembly.GetExecutingAssembly().GetManifestResourceStream(n))using(var m=new MemoryStream()){s.CopyTo(m);return m.ToArray();}}
 static void Install(string d){for(int i=0;i<F.GetLength(0);i++){var p=Path.Combine(d,F[i,1]);Directory.CreateDirectory(Path.GetDirectoryName(p));File.WriteAllBytes(p,Res(F[i,0]));}}
 static void Remove(string d){
  for(int i=0;i<F.GetLength(0);i++){var p=Path.Combine(d,F[i,1]);if(File.Exists(p))File.Delete(p);}
  foreach(var s in new[]{"Localization\\Game\\en","Localization\\Game\\tr","Localization\\Game","Localization"}){var p=Path.Combine(d,C+s);if(Directory.Exists(p)&&Directory.GetFileSystemEntries(p).Length==0)Directory.Delete(p);}}
 // 0 ok, 1 invalid folder, 2 game running, 3 no permission, 4 other
 static int Do(string op,string d,out string err){err="";
  if(!Valid(d)){err="Bu klasörde the cabin game bulunamadı.\n\nSteam'de oyuna sağ tıkla > Yönet > Yerel dosyalara göz at ile açılan klasörü seç.";return 1;}
  if(Running()){err="Oyun şu an açık. Önce oyunu kapat, sonra tekrar dene.";return 2;}
  try{if(op=="/kur")Install(d);else Remove(d);return 0;}
  catch(UnauthorizedAccessException e){err=e.Message;return 3;}catch(Exception e){err=e.Message;return 4;}}
 static void Go(IWin32Window w,string op,string d){string err;int r=Do(op,d,out err);
  if(r==3){try{var p=Process.Start(new ProcessStartInfo(Application.ExecutablePath,op+" \""+d.TrimEnd('\\')+"\""){Verb="runas",UseShellExecute=true});p.WaitForExit();r=p.ExitCode;}catch(System.ComponentModel.Win32Exception){err="Yönetici izni verilmedi, işlem yapılmadı.";}}
  if(r==0)MessageBox.Show(w,op=="/kur"?"Türkçe çeviri kuruldu. Oyunu açabilirsin, iyi oyunlar!":"Çeviri kaldırıldı. Oyun yeniden İngilizce.","Tamam",MessageBoxButtons.OK,MessageBoxIcon.Information);
  else MessageBox.Show(w,err,"Olmadı",MessageBoxButtons.OK,MessageBoxIcon.Warning);}
 [STAThread]static int Main(string[] a){
  if(a.Length==2&&(a[0]=="/kur"||a[0]=="/kaldir")){string e;return Do(a[0],a[1],out e);}
  Application.EnableVisualStyles();Application.SetCompatibleTextRenderingDefault(false);
  var f=new Form{Text="the cabin game - Türkçe Çeviri",ClientSize=new Size(520,190),FormBorderStyle=FormBorderStyle.FixedDialog,MaximizeBox=false,StartPosition=FormStartPosition.CenterScreen,Font=new Font("Segoe UI",10),AutoScaleMode=AutoScaleMode.Dpi};
  var info=new Label{Location=new Point(16,14),Size=new Size(488,44)};
  var box=new TextBox{Location=new Point(16,64),Size=new Size(390,26),Text=Find()};
  info.Text=box.Text!=""?"Oyun bulundu. Kurmak için \"Kur\" düğmesine bas.":"Oyun otomatik bulunamadı. \"Seç...\" ile oyun klasörünü göster.";
  var br=new Button{Text="Seç...",Location=new Point(414,62),Size=new Size(90,30)};
  var ku=new Button{Text="Kur",Location=new Point(16,108),Size=new Size(300,40)};
  var ka=new Button{Text="Kaldır",Location=new Point(326,108),Size=new Size(178,40)};
  var nt=new Label{Text="Resmî olmayan çeviri. Oyunun orijinal dosyaları değiştirilmez.",Location=new Point(16,160),Size=new Size(380,22),ForeColor=Color.DimGray,Font=new Font("Segoe UI",8.5f)};
  var by=new Label{Text="by Elcrezo",Location=new Point(400,156),Size=new Size(104,24),TextAlign=ContentAlignment.MiddleRight,Font=new Font("Segoe UI",10,FontStyle.Bold)};
  br.Click+=delegate{using(var x=new FolderBrowserDialog{Description="the cabin game klasörünü seç",SelectedPath=box.Text})if(x.ShowDialog(f)==DialogResult.OK)box.Text=x.SelectedPath;};
  ku.Click+=delegate{Go(f,"/kur",box.Text.Trim());};ka.Click+=delegate{Go(f,"/kaldir",box.Text.Trim());};
  f.Controls.AddRange(new Control[]{info,box,br,ku,ka,nt,by});f.AcceptButton=ku;f.ActiveControl=ku;Application.Run(f);return 0;}
}
