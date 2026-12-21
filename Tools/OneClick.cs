using System;
using System.Diagnostics;
using System.Drawing;
using System.IO;
using System.IO.Compression;
using System.Reflection;
using System.Security.Cryptography;
using System.Threading;
using System.Threading.Tasks;
using System.Windows.Forms;

// Windows x64, .NET Framework 4.5+. All user data lives outside version folders.
static class OneClick
{
    static readonly Assembly App = Assembly.GetExecutingAssembly();
    static string Digest()
    {
        using (var reader = new StreamReader(App.GetManifestResourceStream("release.sha256")))
            return reader.ReadToEnd().Trim();
    }

    static string Prepare(string home, Action<int> report)
    {
        string hash = Digest();
        string version = Path.Combine(home, "versions", hash.Substring(0, 16));
        Directory.CreateDirectory(home);
        using (var gate = new Mutex(false, "Local\\SafeFactory-" + hash.Substring(0, 16)))
        {
            try { gate.WaitOne(); } catch (AbandonedMutexException) { }
            try
            {
                string ready = Path.Combine(version, ".ready");
                if (File.Exists(ready) && File.ReadAllText(ready) == hash &&
                    File.Exists(Path.Combine(version, @"Game\SafeFactoryUE\Binaries\Win64\SafeFactoryUE.exe")) &&
                    File.Exists(Path.Combine(version, @"Python\python.exe")) &&
                    File.Exists(Path.Combine(version, @"Web\start.py"))) return version;

                string pending = version + "-" + Guid.NewGuid().ToString("N").Substring(0, 8);
                Directory.CreateDirectory(pending);
                string root = Path.GetFullPath(pending) + Path.DirectorySeparatorChar;
                using (var data = App.GetManifestResourceStream("SafeFactory.zip"))
                using (var sha = SHA256.Create())
                {
                    report(3);
                    if (BitConverter.ToString(sha.ComputeHash(data)).Replace("-", "") != hash)
                        throw new InvalidDataException("실행 파일이 손상되었습니다. 다시 받아 주세요.");
                    data.Position = 0;
                    using (var zip = new ZipArchive(data, ZipArchiveMode.Read))
                    {
                        long total = 0, done = 0;
                        foreach (var entry in zip.Entries) total += entry.Length;
                        int last = 0;
                        byte[] block = new byte[1024 * 1024];
                        foreach (var entry in zip.Entries)
                        {
                            const string prefix = "SafeFactory/";
                            if (!entry.FullName.StartsWith(prefix, StringComparison.Ordinal))
                                throw new InvalidDataException(entry.FullName);
                            if (entry.Name.Length == 0) continue;
                            string name = entry.FullName.Substring(prefix.Length);
                            string target = Path.GetFullPath(Path.Combine(root, name));
                            if (name.Contains(":") || !target.StartsWith(root, StringComparison.OrdinalIgnoreCase))
                                throw new InvalidDataException(name);
                            Directory.CreateDirectory(Path.GetDirectoryName(target));
                            using (var input = entry.Open())
                            using (var output = new FileStream(target, FileMode.CreateNew, FileAccess.Write))
                            {
                                int n;
                                while ((n = input.Read(block, 0, block.Length)) > 0)
                                {
                                    output.Write(block, 0, n);
                                    done += n;
                                    int percent = 12 + (int)(86 * done / total);
                                    if (percent != last) report(last = percent);
                                }
                                if (output.Length != entry.Length) throw new InvalidDataException(name);
                            }
                        }
                    }
                }
                File.WriteAllText(Path.Combine(root, ".ready"), hash);
                if (Directory.Exists(version)) Directory.Move(version, pending + "-old");
                Directory.Move(pending, version);
                return version;
            }
            finally { gate.ReleaseMutex(); }
        }
    }

    static Process Start(string home, string folder, bool check)
    {
        var config = new ProcessStartInfo(Path.Combine(folder, @"Python\python.exe"),
            @"-X utf8 -B Web\start.py --game --port 8791" + (check ? " --offline --validate" : ""));
        config.WorkingDirectory = folder;
        config.UseShellExecute = false;
        config.CreateNoWindow = true;
        config.RedirectStandardError = true;
        config.EnvironmentVariables["SF_DATA_HOME"] = Path.Combine(home, "data");
        config.EnvironmentVariables["SF_WEB_ROOT"] = Path.Combine(folder, @"Web\client\dist");
        config.StandardErrorEncoding = System.Text.Encoding.UTF8;
        var server = Process.Start(config);
        server.ErrorDataReceived += (s,e) => {
            if (e.Data != null) try { File.AppendAllText(Path.Combine(home,"startup.log"), e.Data + Environment.NewLine); } catch (IOException) { }
        };
        server.BeginErrorReadLine();
        return server;
    }

    [STAThread]
    static int Main(string[] args)
    {
        bool check = args.Length > 0 && args[0] == "--check";
        string home = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData), "WiseWorkplace", "SafeFactory");
        if (check && args.Length == 2) home = Path.GetFullPath(args[1]);
        if (check)
        {
            try
            {
                var server = Start(home, Prepare(home, p => {}), true);
                server.WaitForExit();
                return server.ExitCode;
            }
            catch (Exception e) { File.WriteAllText(Path.Combine(home,"check-error.txt"), e.ToString()); return 1; }
        }
        Application.EnableVisualStyles();
        var window = new Form {
            Text = "슬기로운 현장생활", ClientSize = new Size(448, 154), StartPosition = FormStartPosition.CenterScreen,
            BackColor = Color.FromArgb(21, 39, 38), ForeColor = Color.White, MaximizeBox = false,
            FormBorderStyle = FormBorderStyle.FixedSingle
        };
        var title = new Label { Text = "슬기로운 현장생활", AutoSize = true, Left = 24, Top = 20, Font = new Font("Malgun Gothic", 16, FontStyle.Bold) };
        var status = new Label { Text = "게임 파일을 확인하고 있습니다.", Left = 26, Top = 68, Width = 404, Height = 44, Font = new Font("Malgun Gothic", 10) };
        var bar = new ProgressBar { Left = 28, Top = 118, Width = 392, Height = 8 };
        window.Controls.AddRange(new Control[] {title, status, bar});
        Process child = null;
        window.Shown += async (s, e) => {
            try
            {
                var progress = new Progress<int>(v => {
                    bar.Value = v;
                    if (v >= 12) status.Text = "첫 실행 준비 중  " + v + "%";
                });
                string path = await Task.Run(() => Prepare(home, ((IProgress<int>)progress).Report));
                if (window.IsDisposed) return;
                bar.Value = 100;
                status.Text = "브라우저에서 게임이 열립니다.\r\n게임을 마친 뒤 이 창을 닫아 주세요.";
                child = Start(home, path, false);
                await Task.Run(() => child.WaitForExit());
                if (child.ExitCode != 0) throw new Exception("시작 기록을 확인해 주세요.\r\n" + Path.Combine(home, "startup.log"));
                window.Close();
            }
            catch (Exception error) { MessageBox.Show(error.Message, window.Text); window.Close(); }
        };
        window.FormClosing += (s,e) => {
            if (child != null && !child.HasExited && e.CloseReason == CloseReason.UserClosing)
            {
                if (MessageBox.Show("실행 중인 게임 연결을 종료할까요?", window.Text, MessageBoxButtons.YesNo) != DialogResult.Yes)
                    e.Cancel = true;
                else try { child.Kill(); } catch (InvalidOperationException) { }
            }
        };
        Application.Run(window);
        return 0;
    }
}
