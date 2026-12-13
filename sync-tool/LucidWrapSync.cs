using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Drawing;
using System.IO;
using System.Text;
using System.Threading;
using System.Windows.Forms;

internal static class Program
{
    [STAThread]
    static int Main(string[] args)
    {
        Application.EnableVisualStyles();
        Application.SetCompatibleTextRenderingDefault(false);
        try
        {
            if (args.Length == 3 && args[0] == "--test")
            {
                // Test mode accepts only fixtures explicitly created in the OS temp directory.
                string root = Path.GetFullPath(args[1]);
                string temp = Path.GetFullPath(Path.GetTempPath());
                if (!root.StartsWith(temp, StringComparison.OrdinalIgnoreCase) ||
                    !File.Exists(Path.Combine(root, ".sync-test-fixture")))
                    throw new Exception("Not an isolated test fixture.");
                new SyncEngine(root, delegate(string line) { File.AppendAllText(Path.Combine(temp, "LucidWrapSync-test.log"), line + Environment.NewLine); }, false)
                    .Run(args[2] == "push");
                return 0;
            }
            string repo;
            if (args.Length == 2 && args[0] == "--repo") repo = Path.GetFullPath(args[1]);
            else
            {
                repo = Path.GetDirectoryName(Application.ExecutablePath);
                string folder = Path.Combine(Path.GetTempPath(), "LucidWrapSync", Guid.NewGuid().ToString("N"));
                Directory.CreateDirectory(folder);
                string copy = Path.Combine(folder, "LucidWrapSync.exe");
                File.Copy(Application.ExecutablePath, copy);
                Process.Start(new ProcessStartInfo(copy, "--repo " + SyncEngine.Quote(repo)) { UseShellExecute = false });
                return 0;
            }
            Application.Run(new SyncForm(repo));
            return 0;
        }
        catch (Exception ex)
        {
            if (args.Length > 0 && args[0] == "--test")
                File.AppendAllText(Path.Combine(Path.GetTempPath(), "LucidWrapSync-test.log"), ex.ToString());
            else MessageBox.Show(ex.Message, "LucidWrap Sync", MessageBoxButtons.OK, MessageBoxIcon.Error);
            return 1;
        }
    }
}

internal sealed class SyncEngine
{
    readonly string repo;
    readonly Action<string> log;
    readonly bool production;
    readonly string git;
    public SyncEngine(string path, Action<string> logger, bool validateOrigin)
    {
        repo = Path.GetFullPath(path).TrimEnd(Path.DirectorySeparatorChar);
        log = logger;
        production = validateOrigin;
        git = FindGit();
    }
    static string FindGit()
    {
        foreach (string basePath in new string[] { Environment.GetFolderPath(Environment.SpecialFolder.ProgramFiles), Environment.GetFolderPath(Environment.SpecialFolder.ProgramFilesX86), Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData) })
        {
            string candidate = Path.Combine(basePath, "Git", "cmd", "git.exe");
            if (File.Exists(candidate)) return candidate;
            candidate = Path.Combine(basePath, "Programs", "Git", "cmd", "git.exe");
            if (File.Exists(candidate)) return candidate;
        }
        return "git.exe";
    }
    public static string Quote(string text)
    {
        StringBuilder result = new StringBuilder("\"");
        int backslashes = 0;
        foreach (char ch in text)
        {
            if (ch == '\\') { backslashes++; continue; }
            if (ch == '"') { result.Append('\\', backslashes * 2 + 1); result.Append(ch); backslashes = 0; continue; }
            result.Append('\\', backslashes); backslashes = 0; result.Append(ch);
        }
        result.Append('\\', backslashes * 2); result.Append('"');
        return result.ToString();
    }
    string Git(params string[] args)
    {
        StringBuilder command = new StringBuilder();
        foreach (string arg in args) { if (command.Length > 0) command.Append(' '); command.Append(Quote(arg)); }
        log("git " + command);
        ProcessStartInfo info = new ProcessStartInfo(git, command.ToString());
        info.WorkingDirectory = repo;
        info.UseShellExecute = false;
        info.CreateNoWindow = true;
        info.RedirectStandardOutput = true;
        info.RedirectStandardError = true;
        info.StandardOutputEncoding = Encoding.UTF8;
        info.StandardErrorEncoding = Encoding.UTF8;
        info.EnvironmentVariables["GIT_TERMINAL_PROMPT"] = "0";
        info.EnvironmentVariables["GIT_LFS_SKIP_SMUDGE"] = "1";
        // LFS must print progress even when launched from the graphical application.
        info.EnvironmentVariables["GIT_LFS_FORCE_PROGRESS"] = "1";
        StringBuilder output = new StringBuilder();
        StringBuilder errors = new StringBuilder();
        using (Process process = new Process())
        {
            process.StartInfo = info;
            process.OutputDataReceived += delegate(object s, DataReceivedEventArgs e) { if (e.Data != null) { lock (output) output.AppendLine(e.Data); log(e.Data); } };
            process.ErrorDataReceived += delegate(object s, DataReceivedEventArgs e) { if (e.Data != null) { lock (errors) { errors.AppendLine(e.Data); if (errors.Length > 16000) errors.Remove(0, errors.Length - 8000); } log(e.Data); } };
            process.Start();
            process.BeginOutputReadLine(); process.BeginErrorReadLine();
            process.WaitForExit();
            if (process.ExitCode != 0) throw new Exception("Git 명령 실패 (" + process.ExitCode + ")\r\n" + command + "\r\n" + errors);
        }
        return output.ToString().Trim();
    }
    public void Run(bool push)
    {
        string actual = Path.GetFullPath(Git("rev-parse", "--show-toplevel")).TrimEnd(Path.DirectorySeparatorChar);
        if (!String.Equals(actual, repo, StringComparison.OrdinalIgnoreCase)) throw new Exception("EXE를 저장소 최상위 폴더에 놓아주세요.");
        if (Git("branch", "--show-current") != "main") throw new Exception("현재 브랜치가 main이 아닙니다. main에서 실행해주세요.");
        string origin = Git("remote", "get-url", "origin");
        if (production && origin != "https://github.com/swsdswsd12-dot/LucidWrap_repo.git" && origin != "git@github.com:swsdswsd12-dot/LucidWrap_repo.git")
            throw new Exception("origin이 LucidWrap_repo 저장소가 아닙니다. 연결을 확인해주세요.");
        Git("lfs", "version");
        Git("lfs", "install", "--local");
        if (push)
        {
            Git("config", "user.name");
            Git("config", "user.email");
            Git("add", "--all");
            string stamp = DateTime.Now.ToString("yyyy-MM-dd HH:mm", System.Globalization.CultureInfo.InvariantCulture);
            Git("commit", "--quiet", "--allow-empty", "-m", stamp);
            Git("push", "--progress", "--force", "--set-upstream", "origin", "HEAD:refs/heads/main");
            string head = Git("rev-parse", "HEAD");
            string remote = Git("ls-remote", "origin", "refs/heads/main");
            if (!remote.StartsWith(head + "\t", StringComparison.Ordinal)) throw new Exception("원격 main과 로컬 커밋이 다릅니다. 동시 작업 여부를 확인해주세요.");
            log("Push 완료 · " + stamp + " · " + head.Substring(0, 8));
        }
        else
        {
            Git("fetch", "--progress", "origin", "+refs/heads/main:refs/remotes/origin/main");
            string remoteHead = Git("rev-parse", "refs/remotes/origin/main");
            // Download and validate first, so a network failure does not erase local work.
            Git("lfs", "fetch", "--include=", "--exclude=", "origin", remoteHead);
            Git("lfs", "fsck", "--objects", remoteHead);
            Git("reset", "--hard", remoteHead);
            // The confirmed overwrite includes untracked and ignored local files.
            // Git metadata and nested Git repositories retain Git's native protections.
            Git("clean", "-fdx");
            Git("lfs", "checkout");
            Git("branch", "--set-upstream-to=origin/main", "main");
            if (Git("rev-parse", "HEAD") != remoteHead || Git("status", "--porcelain").Length != 0)
                throw new Exception("덮어쓰기 후 검증에 실패했습니다. 로그를 확인해주세요.");
            log("Pull 완료 · " + remoteHead.Substring(0, 8));
        }
    }
}

internal sealed class SyncForm : Form
{
    readonly string repo;
    readonly TextBox output;
    readonly Label status;
    readonly Button push;
    readonly Button pull;
    readonly ProgressBar progress;
    bool running;
    readonly string logFile;
    readonly object logLock = new object();
    public SyncForm(string path)
    {
        repo = path;
        Text = "LucidWrap · 매장 / 집 동기화";
        Size = new Size(850, 650); MinimumSize = new Size(750, 580);
        StartPosition = FormStartPosition.CenterScreen;
        Font = new Font("맑은 고딕", 10);
        BackColor = Color.FromArgb(245, 247, 250);
        Icon = SystemIcons.Application;
        string logs = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData), "LucidWrapSync", "logs");
        Directory.CreateDirectory(logs);
        logFile = Path.Combine(logs, DateTime.Now.ToString("yyyyMMdd_HHmmss") + "_" + Process.GetCurrentProcess().Id + ".log");
        TableLayoutPanel layout = new TableLayoutPanel { Dock = DockStyle.Fill, Padding = new Padding(24), ColumnCount = 1, RowCount = 7 };
        layout.RowStyles.Add(new RowStyle(SizeType.Absolute, 45));
        layout.RowStyles.Add(new RowStyle(SizeType.Absolute, 45));
        layout.RowStyles.Add(new RowStyle(SizeType.Absolute, 75));
        layout.RowStyles.Add(new RowStyle(SizeType.Absolute, 60));
        layout.RowStyles.Add(new RowStyle(SizeType.Absolute, 35));
        layout.RowStyles.Add(new RowStyle(SizeType.Absolute, 12));
        layout.RowStyles.Add(new RowStyle(SizeType.Percent, 100));
        Controls.Add(layout);
        layout.Controls.Add(new Label { Text = "LucidWrap 동기화", Dock = DockStyle.Fill, Font = new Font("맑은 고딕", 20, FontStyle.Bold) });
        layout.Controls.Add(new Label { Text = "작업 폴더  " + repo + "\r\n대상  origin / main", Dock = DockStyle.Fill, AutoEllipsis = true });
        FlowLayoutPanel actions = new FlowLayoutPanel { Dock = DockStyle.Fill, WrapContents = false };
        push = MakeButton("Push  ·  이 PC → GitHub", Color.FromArgb(24, 89, 180));
        pull = MakeButton("Pull  ·  GitHub → 이 PC", Color.FromArgb(35, 111, 88));
        push.Click += delegate { StartSync(true); }; pull.Click += delegate { StartSync(false); };
        actions.Controls.Add(push); actions.Controls.Add(pull); layout.Controls.Add(actions);
        layout.Controls.Add(new Label { Text = "퇴근 전 Push → 다른 PC에서 작업 시작 전 Pull\r\n커밋 메시지는 이 PC의 현재 시각으로 자동 생성됩니다.  yyyy-MM-dd HH:mm", Dock = DockStyle.Fill });
        status = new Label { Text = "준비됨 · 실행할 동작을 선택하세요", Dock = DockStyle.Fill };
        layout.Controls.Add(status);
        progress = new ProgressBar { Dock = DockStyle.Fill, Style = ProgressBarStyle.Blocks }; layout.Controls.Add(progress);
        output = new TextBox { Dock = DockStyle.Fill, Multiline = true, ReadOnly = true, ScrollBars = ScrollBars.Both, WordWrap = false, BackColor = Color.White, Font = new Font("Consolas", 9) };
        layout.Controls.Add(output);
        FormClosing += delegate(object sender, FormClosingEventArgs e) { if (running) { e.Cancel = true; MessageBox.Show(this, "동기화가 실행 중입니다. 완료 또는 오류 메시지를 기다려주세요.", "작업 진행 중"); } };
        Log("로그 파일  " + logFile);
    }
    static Button MakeButton(string text, Color color)
    {
        return new Button { Text = text, Width = 340, Height = 57, Margin = new Padding(0, 5, 12, 5), FlatStyle = FlatStyle.Flat, BackColor = color, ForeColor = Color.White, Font = new Font("맑은 고딕", 11, FontStyle.Bold) };
    }
    void Log(string line)
    {
        lock (logLock) File.AppendAllText(logFile, DateTime.Now.ToString("HH:mm:ss") + " " + line + Environment.NewLine, Encoding.UTF8);
        if (IsDisposed) return;
        Action append = delegate { if (output.TextLength > 150000) output.Clear(); output.AppendText(line + Environment.NewLine); };
        if (InvokeRequired) BeginInvoke(append); else append();
    }
    void StartSync(bool isPush)
    {
        string warning = isPush
            ? "이 PC의 변경·추가·삭제를 커밋하고 GitHub main을 강제로 덮어씁니다.\r\n원격에만 있던 커밋은 main에서 사라집니다.\r\n.gitignore에 의해 제외된 새 파일은 업로드되지 않습니다."
            : "GitHub main으로 이 PC의 파일을 덮어씁니다.\r\n미커밋 수정과 원격에 없는 파일·폴더는 삭제됩니다.\r\n.gitignore로 제외된 파일도 삭제 대상입니다.\r\n편집 중인 문서와 프로그램을 먼저 닫아주세요.";
        if (MessageBox.Show(this, warning + "\r\n\r\n대상 폴더\r\n" + repo + "\r\n\r\n진행할까요?", isPush ? "Push 확인" : "Pull 확인", MessageBoxButtons.YesNo, MessageBoxIcon.Warning, MessageBoxDefaultButton.Button2) != DialogResult.Yes) return;
        running = true; push.Enabled = pull.Enabled = false;
        progress.Style = ProgressBarStyle.Marquee;
        status.Text = isPush ? "Push 실행 중 · 대용량 파일 업로드는 오래 걸릴 수 있습니다" : "Pull 실행 중 · 원본 다운로드 및 로컬 교체";
        Thread worker = new Thread(delegate()
        {
            string error = null;
            try { new SyncEngine(repo, Log, true).Run(isPush); }
            catch (Exception ex) { error = ex.Message; Log("실패 · " + error); }
            BeginInvoke(new Action(delegate
            {
                running = false; push.Enabled = pull.Enabled = true; progress.Style = ProgressBarStyle.Blocks;
                status.Text = error == null ? "완료 · " + (isPush ? "GitHub 반영 검증 완료" : "로컬 교체 검증 완료") : "실패 · 아래 로그를 확인하세요. 완료로 처리되지 않았습니다.";
                MessageBox.Show(this, error == null ? status.Text : "동기화를 완료하지 못했습니다.\r\n\r\n" + error + "\r\n\r\n로그\r\n" + logFile, "LucidWrap Sync", MessageBoxButtons.OK, error == null ? MessageBoxIcon.Information : MessageBoxIcon.Error);
            }));
        });
        worker.IsBackground = false; worker.Start();
    }
}
