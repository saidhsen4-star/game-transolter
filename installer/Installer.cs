using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Drawing;
using System.Drawing.Text;
using System.IO;
using System.IO.Compression;
using System.Reflection;
using System.Runtime.InteropServices;
using System.Text;
using System.Threading;
using System.Windows.Forms;
using Microsoft.Win32;

namespace PbzKurdishInstaller
{
    static class Program
    {
        [STAThread]
        static void Main()
        {
            Application.EnableVisualStyles();
            Application.SetCompatibleTextRenderingDefault(false);
            Application.Run(new InstallerForm());
        }
    }

    public class InstallerForm : Form
    {
        // ---------- palette ----------
        static readonly Color Bg = Color.FromArgb(24, 24, 27);
        static readonly Color Panel = Color.FromArgb(34, 34, 38);
        static readonly Color Gold = Color.FromArgb(212, 175, 55);
        static readonly Color TextCol = Color.FromArgb(235, 235, 235);
        static readonly Color Muted = Color.FromArgb(160, 160, 165);
        static readonly Color Accent = Color.FromArgb(150, 40, 45);

        private TextBox pathBox;
        private Button browseBtn;
        private Button installBtn;
        private Button uninstallBtn;
        private Button launchBtn;
        private ProgressBar bar;
        private Label statusLbl;
        private Label detectLbl;

        private static PrivateFontCollection pfc;
        private static IntPtr fontPtr = IntPtr.Zero;
        private static Font uiFont;
        private static Font uiFontBold;
        private static Font uiFontSmall;
        private static Font uiFontTitle;

        private bool installed = false;

        public InstallerForm()
        {
            LoadFonts();
            BuildUi();
            string found = FindGameDir();
            if (found != null)
            {
                pathBox.Text = found;
                detectLbl.Text = "یاری هەڵکەوت: " + found;
                detectLbl.ForeColor = Color.FromArgb(120, 200, 120);
            }
            else
            {
                detectLbl.Text = "شوێنی یاری نەدۆزرایەوە — تکایە دەستی هەڵبژێرە.";
                detectLbl.ForeColor = Color.FromArgb(230, 170, 90);
            }
            UpdateButtons();
        }

        // ================= fonts =================
        static byte[] ReadResource(string name)
        {
            var asm = Assembly.GetExecutingAssembly();
            using (var s = asm.GetManifestResourceStream(name))
            {
                if (s == null) throw new Exception("resource missing: " + name);
                var ms = new MemoryStream();
                s.CopyTo(ms);
                return ms.ToArray();
            }
        }

        static void LoadFonts()
        {
            pfc = new PrivateFontCollection();
            try
            {
                byte[] data = ReadResource("Rabar.ttf");
                fontPtr = Marshal.AllocCoTaskMem(data.Length);
                Marshal.Copy(data, 0, fontPtr, data.Length);
                pfc.AddMemoryFont(fontPtr, data.Length);
            }
            catch { }
            FontFamily fam = null;
            try { if (pfc.Families.Length > 0) fam = pfc.Families[0]; } catch { }
            if (fam == null)
            {
                fam = new FontFamily("Segoe UI");
            }
            uiFont = new Font(fam, 10.5f, FontStyle.Regular, GraphicsUnit.Point);
            uiFontBold = new Font(fam, 10.5f, FontStyle.Bold, GraphicsUnit.Point);
            uiFontSmall = new Font(fam, 9f, FontStyle.Regular, GraphicsUnit.Point);
            uiFontTitle = new Font(fam, 21f, FontStyle.Bold, GraphicsUnit.Point);
        }

        // ================= UI =================
        private void BuildUi()
        {
            Text = "کوردی بۆ فانتۆم بلەید زێرۆ — دامەزراندن";
            StartPosition = FormStartPosition.CenterScreen;
            FormBorderStyle = FormBorderStyle.FixedSingle;
            MaximizeBox = false;
            ClientSize = new Size(760, 448);
            BackColor = Bg;
            ForeColor = TextCol;
            RightToLeft = RightToLeft.Yes;
            RightToLeftLayout = true;
            Font = uiFont;

            var title = new Label();
            title.Text = "کوردی (سۆرانی) بۆ فانتۆم بلەید زێرۆ";
            title.Font = uiFontTitle;
            title.ForeColor = Gold;
            title.AutoSize = false;
            title.TextAlign = ContentAlignment.MiddleCenter;
            title.SetBounds(0, 18, 760, 46);
            Controls.Add(title);

            var sub = new Label();
            sub.Text = "وەشانی 1.0.0  •  فۆنتی Rabar (قەبارە 15)  •  زمانی یاری: کوردی";
            sub.Font = uiFontSmall;
            sub.ForeColor = Muted;
            sub.TextAlign = ContentAlignment.MiddleCenter;
            sub.SetBounds(0, 64, 760, 22);
            Controls.Add(sub);

            var line = new Panel();
            line.BackColor = Color.FromArgb(60, 60, 66);
            line.SetBounds(40, 96, 680, 1);
            Controls.Add(line);

            var lblPath = new Label();
            lblPath.Text = "شوێنی یاری:";
            lblPath.Font = uiFontBold;
            lblPath.ForeColor = TextCol;
            lblPath.SetBounds(40, 118, 110, 26);
            Controls.Add(lblPath);

            pathBox = new TextBox();
            pathBox.Font = uiFontSmall;
            pathBox.SetBounds(160, 116, 450, 28);
            pathBox.RightToLeft = RightToLeft.No; // paths are LTR
            Controls.Add(pathBox);

            browseBtn = MakeButton("گەڕان", 620, 114, 100, 32, false);
            browseBtn.Click += delegate { Browse(); };
            Controls.Add(browseBtn);

            detectLbl = new Label();
            detectLbl.Font = uiFontSmall;
            detectLbl.ForeColor = Muted;
            detectLbl.AutoSize = false;
            detectLbl.SetBounds(40, 150, 680, 22);
            detectLbl.TextAlign = ContentAlignment.MiddleRight;
            Controls.Add(detectLbl);

            var box = new Panel();
            box.BackColor = Panel;
            box.SetBounds(40, 182, 680, 112);
            Controls.Add(box);

            var info = new Label();
            info.Text = "ئەم پاکێتە:\n" +
                        "•  هەموو دەقەکانی یاری بە کوردی (سۆرانی) دەکات\n" +
                        "•  فۆنتی Rabar بە قەبارەی 15 دادەمەزرێنێت\n" +
                        "•  ناوی زمان لە لیستەکەدا: «کوردی (سۆرانی)»\n" +
                        "تکایە پێش دامەزراندن یارییەکە دابخە.";
            info.Font = uiFontSmall;
            info.ForeColor = TextCol;
            info.SetBounds(14, 8, 650, 82);
            info.TextAlign = ContentAlignment.TopRight;
            box.Controls.Add(info);

            bar = new ProgressBar();
            bar.SetBounds(40, 306, 680, 18);
            bar.Minimum = 0; bar.Maximum = 100;
            Controls.Add(bar);

            statusLbl = new Label();
            statusLbl.Text = "ئامادەیە.";
            statusLbl.Font = uiFontSmall;
            statusLbl.ForeColor = Muted;
            statusLbl.SetBounds(40, 328, 680, 22);
            statusLbl.TextAlign = ContentAlignment.MiddleRight;
            Controls.Add(statusLbl);

            installBtn = MakeButton("دامەزراندن", 40, 362, 170, 46, true);
            installBtn.Click += delegate { StartInstall(); };
            Controls.Add(installBtn);

            uninstallBtn = MakeButton("لابردن", 220, 362, 130, 46, false);
            uninstallBtn.Click += delegate { StartUninstall(); };
            Controls.Add(uninstallBtn);

            launchBtn = MakeButton("دەستپێکردنی یاری", 360, 362, 200, 46, false);
            launchBtn.Click += delegate { LaunchGame(); };
            launchBtn.Enabled = false;
            Controls.Add(launchBtn);

            var closeBtn = MakeButton("داخستن", 600, 362, 120, 46, false);
            closeBtn.Click += delegate { Close(); };
            Controls.Add(closeBtn);
        }

        private Button MakeButton(string text, int x, int y, int w, int h, bool primary)
        {
            var b = new Button();
            b.Text = text;
            b.Font = uiFontBold;
            b.SetBounds(x, y, w, h);
            b.FlatStyle = FlatStyle.Flat;
            b.FlatAppearance.BorderSize = primary ? 0 : 1;
            b.FlatAppearance.BorderColor = Color.FromArgb(80, 80, 88);
            b.BackColor = primary ? Accent : Panel;
            b.ForeColor = primary ? Color.White : TextCol;
            b.Cursor = Cursors.Hand;
            b.UseVisualStyleBackColor = false;
            return b;
        }

        // ================= detection =================
        static bool IsGameDir(string dir)
        {
            try
            {
                if (string.IsNullOrWhiteSpace(dir)) return false;
                return File.Exists(Path.Combine(dir, @"platform\steam\PBZ.exe"));
            }
            catch { return false; }
        }

        static string FindGameDir()
        {
            string[] direct = new string[]
            {
                @"C:\Program Files (x86)\DODI-Repacks\Phantom Blade Zero",
                @"C:\Program Files\DODI-Repacks\Phantom Blade Zero",
                @"C:\Program Files (x86)\Steam\steamapps\common\Phantom Blade Zero",
                @"C:\Program Files\Steam\steamapps\common\Phantom Blade Zero",
                @"D:\Steam\steamapps\common\Phantom Blade Zero",
                @"D:\SteamLibrary\steamapps\common\Phantom Blade Zero",
                @"E:\SteamLibrary\steamapps\common\Phantom Blade Zero",
                @"D:\Games\Phantom Blade Zero",
                @"E:\Games\Phantom Blade Zero",
            };
            foreach (var d in direct) if (IsGameDir(d)) return d;

            // registry uninstall entries
            try
            {
                string[] roots = new string[]
                {
                    @"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall",
                    @"SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall"
                };
                foreach (var root in roots)
                {
                    using (var key = Registry.LocalMachine.OpenSubKey(root))
                    {
                        if (key == null) continue;
                        foreach (var sub in key.GetSubKeyNames())
                        {
                            using (var k = key.OpenSubKey(sub))
                            {
                                if (k == null) continue;
                                object dn = k.GetValue("DisplayName");
                                if (dn == null) continue;
                                string s = dn.ToString();
                                if (s.IndexOf("Phantom Blade", StringComparison.OrdinalIgnoreCase) < 0) continue;
                                object loc = k.GetValue("InstallLocation");
                                if (loc != null && IsGameDir(loc.ToString())) return loc.ToString();
                            }
                        }
                    }
                }
            }
            catch { }

            // Steam libraries
            try
            {
                string steam = null;
                using (var k = Registry.CurrentUser.OpenSubKey(@"Software\Valve\Steam"))
                    if (k != null) { var v = k.GetValue("SteamPath"); if (v != null) steam = v.ToString(); }
                if (steam == null)
                {
                    using (var k = Registry.LocalMachine.OpenSubKey(@"SOFTWARE\WOW6432Node\Valve\Steam"))
                        if (k != null) { var v = k.GetValue("InstallPath"); if (v != null) steam = v.ToString(); }
                }
                if (steam != null)
                {
                    var libs = new List<string>();
                    libs.Add(steam);
                    string vdf = Path.Combine(steam, @"steamapps\libraryfolders.vdf");
                    if (File.Exists(vdf))
                    {
                        string txt = File.ReadAllText(vdf);
                        foreach (System.Text.RegularExpressions.Match m in
                                 System.Text.RegularExpressions.Regex.Matches(txt, "\"path\"\\s+\"([^\"]+)\""))
                        {
                            string p = m.Groups[1].Value.Replace(@"\\", @"\");
                            if (!libs.Contains(p)) libs.Add(p);
                        }
                    }
                    foreach (var l in libs)
                    {
                        string cand = Path.Combine(l, @"steamapps\common\Phantom Blade Zero");
                        if (IsGameDir(cand)) return cand;
                    }
                }
            }
            catch { }

            return null;
        }

        private void Browse()
        {
            using (var dlg = new FolderBrowserDialog())
            {
                dlg.Description = "شوێنی دامەزراندنی یاری هەڵبژێرە (ئەو فۆڵدەرەی platform و ProjectPBZ تێدایە)";
                dlg.ShowNewFolderButton = false;
                if (dlg.ShowDialog(this) == DialogResult.OK)
                {
                    pathBox.Text = dlg.SelectedPath;
                    ValidatePath();
                }
            }
        }

        private bool ValidatePath()
        {
            string dir = pathBox.Text.Trim();
            if (IsGameDir(dir))
            {
                detectLbl.Text = "یاری هەڵکەوت: " + dir;
                detectLbl.ForeColor = Color.FromArgb(120, 200, 120);
                return true;
            }
            detectLbl.Text = "شوێنەکە دروست نییە — پێویستە platform\\steam\\PBZ.exe تێدا بێت.";
            detectLbl.ForeColor = Color.FromArgb(230, 120, 110);
            return false;
        }

        private void UpdateButtons()
        {
            installBtn.Enabled = true;
            launchBtn.Enabled = installed;
        }

        private bool GameRunning()
        {
            try { return Process.GetProcessesByName("PBZ").Length > 0; } catch { return false; }
        }

        // ================= install =================
        private void StartInstall()
        {
            if (!ValidatePath()) return;
            if (GameRunning())
            {
                MessageBox.Show(this, "تکایە سەرەتا یارییەکە دابخە، پاشان دامەزراندن بکە.", "یاری کراوەتەوە",
                    MessageBoxButtons.OK, MessageBoxIcon.Warning);
                return;
            }
            string dir = pathBox.Text.Trim();
            installBtn.Enabled = false;
            uninstallBtn.Enabled = false;
            browseBtn.Enabled = false;
            bar.Value = 0;
            statusLbl.Text = "دەستپێکردنی دامەزراندن...";

            var th = new Thread(delegate () { DoInstall(dir); });
            th.IsBackground = true;
            th.Start();
        }

        private void Ui(Action a)
        {
            if (InvokeRequired) BeginInvoke(a); else a();
        }

        private void DoInstall(string dir)
        {
            try
            {
                string mods = Path.Combine(dir, @"ProjectPBZ\Content\Paks\~mods");
                string steamDir = Path.Combine(dir, @"platform\steam");
                Directory.CreateDirectory(mods);

                // backup
                string stamp = DateTime.Now.ToString("yyyyMMdd_HHmmss");
                string backup = Path.Combine(mods, "_kurdish_backup_" + stamp);
                Directory.CreateDirectory(backup);
                foreach (var f in Directory.GetFiles(mods))
                {
                    string n = Path.GetFileName(f);
                    if (n.StartsWith("zzz_Arabic_P.", StringComparison.OrdinalIgnoreCase) ||
                        n.StartsWith("zzz_Kurdish", StringComparison.OrdinalIgnoreCase))
                    {
                        File.Copy(f, Path.Combine(backup, n), true);
                    }
                }
                string dll = Path.Combine(steamDir, "version.dll");
                string dllBak = Path.Combine(steamDir, "version.dll.before-kurdish");
                if (File.Exists(dll) && !File.Exists(dllBak))
                    File.Copy(dll, dllBak, true);

                // extract
                byte[] zipBytes = ReadResource("payload.zip");
                using (var ms = new MemoryStream(zipBytes))
                using (var zip = new ZipArchive(ms, ZipArchiveMode.Read))
                {
                    long total = 0;
                    foreach (var e in zip.Entries) total += e.Length;
                    long done = 0;
                    foreach (var e in zip.Entries)
                    {
                        string rel = e.FullName.Replace('/', '\\');
                        string target = Path.Combine(dir, rel);
                        Directory.CreateDirectory(Path.GetDirectoryName(target));
                        Ui(delegate { statusLbl.Text = "نووسین: " + Path.GetFileName(target); });
                        using (var src = e.Open())
                        using (var dst = File.Create(target))
                        {
                            byte[] buf = new byte[81920];
                            int n;
                            while ((n = src.Read(buf, 0, buf.Length)) > 0)
                            {
                                dst.Write(buf, 0, n);
                                done += n;
                                int pct = (int)(done * 100 / Math.Max(1, total));
                                Ui(delegate { if (pct > bar.Value) bar.Value = pct; });
                            }
                        }
                    }
                }

                Ui(delegate
                {
                    bar.Value = 100;
                    statusLbl.Text = "دامەزراندن تەواو بوو. یاری دەتوانرێت دەستپێبکرێت.";
                    statusLbl.ForeColor = Color.FromArgb(120, 200, 120);
                    installed = true;
                    installBtn.Enabled = true;
                    uninstallBtn.Enabled = true;
                    browseBtn.Enabled = true;
                    launchBtn.Enabled = true;
                });
            }
            catch (Exception ex)
            {
                Ui(delegate
                {
                    statusLbl.Text = "هەڵە: " + ex.Message;
                    statusLbl.ForeColor = Color.FromArgb(230, 120, 110);
                    installBtn.Enabled = true;
                    uninstallBtn.Enabled = true;
                    browseBtn.Enabled = true;
                    MessageBox.Show(this, "هەڵەیەک ڕوویدا:\n" + ex.Message, "هەڵە",
                        MessageBoxButtons.OK, MessageBoxIcon.Error);
                });
            }
        }

        // ================= uninstall =================
        private void StartUninstall()
        {
            if (!ValidatePath()) return;
            if (GameRunning())
            {
                MessageBox.Show(this, "تکایە سەرەتا یارییەکە دابخە.", "یاری کراوەتەوە",
                    MessageBoxButtons.OK, MessageBoxIcon.Warning);
                return;
            }
            var r = MessageBox.Show(this,
                "دەتەوێت مۆدی کوردی لابەردەیت و دۆخی پێشوو بگەڕێنیتەوە؟",
                "لابردن", MessageBoxButtons.YesNo, MessageBoxIcon.Question);
            if (r != DialogResult.Yes) return;

            try
            {
                string dir = pathBox.Text.Trim();
                string mods = Path.Combine(dir, @"ProjectPBZ\Content\Paks\~mods");
                string steamDir = Path.Combine(dir, @"platform\steam");

                foreach (var f in Directory.GetFiles(mods))
                {
                    string n = Path.GetFileName(f);
                    if (n.StartsWith("zzz_Arabic_P.", StringComparison.OrdinalIgnoreCase) ||
                        n.StartsWith("zzz_Kurdish", StringComparison.OrdinalIgnoreCase))
                        File.Delete(f);
                }

                string dll = Path.Combine(steamDir, "version.dll");
                string dllBak = Path.Combine(steamDir, "version.dll.before-kurdish");
                if (File.Exists(dllBak))
                {
                    File.Copy(dllBak, dll, true);
                    File.Delete(dllBak);
                }

                // restore latest backup
                string[] backups = Directory.GetDirectories(mods, "_kurdish_backup_*");
                Array.Sort(backups);
                if (backups.Length > 0)
                {
                    string last = backups[backups.Length - 1];
                    foreach (var f in Directory.GetFiles(last))
                        File.Copy(f, Path.Combine(mods, Path.GetFileName(f)), true);
                }

                statusLbl.Text = "مۆدەکە لابرا و دۆخی پێشوو گەڕێنرایەوە.";
                statusLbl.ForeColor = Color.FromArgb(230, 200, 120);
                launchBtn.Enabled = false;
                installed = false;
            }
            catch (Exception ex)
            {
                MessageBox.Show(this, "هەڵە لە لابردن:\n" + ex.Message, "هەڵە",
                    MessageBoxButtons.OK, MessageBoxIcon.Error);
            }
        }

        private void LaunchGame()
        {
            try
            {
                string dir = pathBox.Text.Trim();
                string exe = Path.Combine(dir, @"platform\steam\PBZ.exe");
                var psi = new ProcessStartInfo(exe);
                psi.WorkingDirectory = Path.GetDirectoryName(exe);
                Process.Start(psi);
                Close();
            }
            catch (Exception ex)
            {
                MessageBox.Show(this, "نەتوانرا یاری دەستپێبکرێت:\n" + ex.Message, "هەڵە",
                    MessageBoxButtons.OK, MessageBoxIcon.Error);
            }
        }
    }
}
