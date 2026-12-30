import os, re, subprocess
ROOT = r"C:\Users\Blake\Documents\_Projects\P\Project FBot"
APP = os.path.join(ROOT, "FBot-Remaster", "FNFBot20")
SLN = os.path.join(ROOT, "FBot-Remaster", "FNFBot20.sln")

def rd(p):
    raw = open(p, "rb").read()
    bom = raw.startswith(b"\xef\xbb\xbf")
    t = raw.decode("utf-8-sig")
    crlf = "\r\n" in t
    return t.replace("\r\n", "\n"), bom, crlf
def wr(p, t, bom, crlf):
    if crlf: t = t.replace("\n", "\r\n")
    open(p, "wb").write((b"\xef\xbb\xbf" if bom else b"") + t.encode("utf-8"))
def rep(t, old, new, label):
    c = t.count(old)
    assert c == 1, "%s: expected 1 match, got %d" % (label, c)
    return t.replace(old, new)
def new_file(rel, text):
    p = os.path.join(APP, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "wb").write(b"\xef\xbb\xbf" + text.replace("\n", "\r\n").encode("utf-8"))
    print("wrote", rel)

# ---------------- UI\Theme.cs ----------------
new_file(r"UI\Theme.cs", r'''using System;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.Windows.Forms;

namespace FNFBot20.UI
{
    // Design tokens and drawing helpers for the main window. No bot or directory logic lives here.
    public static class Theme
    {
        public static readonly Color AppBg    = Color.FromArgb(11, 14, 26);     // #0B0E1A
        public static readonly Color Surface  = Color.FromArgb(18, 23, 42);     // #12172A
        public static readonly Color Elevated = Color.FromArgb(22, 28, 51);     // #161C33
        public static readonly Color Stage    = Color.FromArgb(14, 19, 35);     // playfield
        public static readonly Color Track    = Color.FromArgb(40, 49, 80);     // switch off, hover
        public static readonly Color Hairline = Color.FromArgb(33, 38, 51);     // 16% slate on AppBg
        public static readonly Color Text     = Color.FromArgb(241, 245, 249);  // #F1F5F9
        public static readonly Color Muted    = Color.FromArgb(148, 163, 184);  // #94A3B8
        public static readonly Color LogText  = Color.FromArgb(203, 213, 225);  // #CBD5E1
        public static readonly Color Accent   = Color.FromArgb(99, 102, 241);   // #6366F1
        public static readonly Color AccentHi = Color.FromArgb(129, 132, 255);
        public static readonly Color AccentDn = Color.FromArgb(79, 70, 229);
        public static readonly Color Focus    = Color.FromArgb(56, 189, 248);   // #38BDF8
        public static readonly Color Warn     = Color.FromArgb(245, 158, 11);   // #F59E0B
        public static readonly Color Success  = Color.FromArgb(16, 185, 129);   // #10B981
        public static readonly Color Danger   = Color.FromArgb(239, 68, 68);    // #EF4444
        public static readonly Color DangerDn = Color.FromArgb(220, 38, 38);

        private static string mono;
        private static Font nodeGroup;
        private static Font nodeLeaf;

        public static Font NodeGroup { get { return nodeGroup ?? (nodeGroup = Ui(9.5F, FontStyle.Bold)); } }
        public static Font NodeLeaf  { get { return nodeLeaf ?? (nodeLeaf = Ui(9F)); } }

        public static string MonoFamily
        {
            get
            {
                if (mono == null)
                {
                    mono = IsInstalled("Cascadia Mono") ? "Cascadia Mono"
                         : IsInstalled("Cascadia Code") ? "Cascadia Code"
                         : IsInstalled("JetBrains Mono") ? "JetBrains Mono"
                         : "Consolas";
                }
                return mono;
            }
        }

        private static bool IsInstalled(string family)
        {
            foreach (FontFamily f in FontFamily.Families)
                if (f.Name.Equals(family, StringComparison.OrdinalIgnoreCase))
                    return true;
            return false;
        }

        public static Font Ui(float size, FontStyle style = FontStyle.Regular)
        {
            return new Font("Segoe UI", size, style, GraphicsUnit.Point);
        }

        public static Font Mono(float size, FontStyle style = FontStyle.Regular)
        {
            return new Font(MonoFamily, size, style, GraphicsUnit.Point);
        }

        public static GraphicsPath RoundRect(Rectangle r, int radius)
        {
            int d = Math.Max(1, radius * 2);
            GraphicsPath p = new GraphicsPath();
            p.AddArc(r.X, r.Y, d, d, 180, 90);
            p.AddArc(r.Right - d, r.Y, d, d, 270, 90);
            p.AddArc(r.Right - d, r.Bottom - d, d, d, 0, 90);
            p.AddArc(r.X, r.Bottom - d, d, d, 90, 90);
            p.CloseFigure();
            return p;
        }

        public static void DrawRoundBorder(Graphics g, Rectangle r, int radius, Color color, float width)
        {
            g.SmoothingMode = SmoothingMode.AntiAlias;
            using (GraphicsPath p = RoundRect(r, radius))
            using (Pen pen = new Pen(color, width))
                g.DrawPath(pen, p);
        }

        public static void FillRound(Graphics g, Rectangle r, int radius, Color color)
        {
            g.SmoothingMode = SmoothingMode.AntiAlias;
            using (GraphicsPath p = RoundRect(r, radius))
            using (SolidBrush b = new SolidBrush(color))
                g.FillPath(b, p);
        }

        // Clips a control to a rounded rectangle. Radius 0 removes the clip.
        public static void Round(Control c, int radius)
        {
            if (c.Width <= 0 || c.Height <= 0) return;
            if (radius <= 0) { c.Region = null; return; }
            using (GraphicsPath p = RoundRect(new Rectangle(0, 0, c.Width, c.Height), radius))
                c.Region = new Region(p);
        }

        public static void SetRound(Control c, int radius)
        {
            Round(c, radius);
            c.SizeChanged += (s, e) => Round(c, radius);
        }

        // A bordered, rounded surface. The border colour can change at runtime (e.g. focus).
        public static void Card(Control c, Color fill, int radius, Func<Color> borderOf = null)
        {
            c.BackColor = fill;
            SetRound(c, radius);
            c.Paint += (s, e) => DrawRoundBorder(e.Graphics,
                new Rectangle(0, 0, c.Width - 1, c.Height - 1), radius,
                borderOf == null ? Hairline : borderOf(), 1f);
        }

        public static void StyleButton(Button b, Color normal, Color hover, Color down, Color fore, int radius)
        {
            b.FlatStyle = FlatStyle.Flat;
            b.FlatAppearance.BorderSize = 0;
            b.FlatAppearance.MouseOverBackColor = hover;
            b.FlatAppearance.MouseDownBackColor = down;
            b.UseVisualStyleBackColor = false;
            b.BackColor = normal;
            b.ForeColor = fore;
            b.Cursor = Cursors.Hand;
            SetRound(b, radius);
        }

        // Keyboard focus ring (cyan), shown only when focus came from the keyboard.
        public static void FocusRing(Button b, int radius)
        {
            b.GotFocus += (s, e) => b.Invalidate();
            b.LostFocus += (s, e) => b.Invalidate();
            b.Paint += (s, e) =>
            {
                if (b.Focused && b.ShowFocusCues)
                    DrawRoundBorder(e.Graphics, new Rectangle(1, 1, b.Width - 3, b.Height - 3), radius, Focus, 2f);
            };
        }
    }
}
''')

# ---------------- UI\ToggleSwitch.cs ----------------
new_file(r"UI\ToggleSwitch.cs", r'''using System;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.Windows.Forms;

namespace FNFBot20.UI
{
    // A CheckBox drawn as a sliding switch. Same API as CheckBox (Checked, CheckedChanged, Text).
    public class ToggleSwitch : CheckBox
    {
        private const int TrackW = 38;
        private const int TrackH = 20;

        public ToggleSwitch()
        {
            SetStyle(ControlStyles.UserPaint | ControlStyles.AllPaintingInWmPaint |
                     ControlStyles.OptimizedDoubleBuffer | ControlStyles.ResizeRedraw |
                     ControlStyles.SupportsTransparentBackColor, true);
            Appearance = Appearance.Normal;
            FlatStyle = FlatStyle.Flat;
            Cursor = Cursors.Hand;
            BackColor = Theme.AppBg;
            ForeColor = Theme.Text;
            Size = new Size(150, 24);
        }

        protected override void OnPaint(PaintEventArgs e)
        {
            Graphics g = e.Graphics;
            g.SmoothingMode = SmoothingMode.AntiAlias;
            g.Clear(BackColor);

            int trackY = (Height - TrackH) / 2;
            Rectangle track = new Rectangle(0, trackY, TrackW, TrackH);
            bool on = Checked;

            Color trackColor = !Enabled ? Theme.Track : (on ? Theme.Accent : Theme.Track);
            using (GraphicsPath p = Theme.RoundRect(track, TrackH / 2))
            using (SolidBrush b = new SolidBrush(trackColor))
                g.FillPath(b, p);
            if (!on)
                Theme.DrawRoundBorder(g, new Rectangle(track.X, track.Y, track.Width - 1, track.Height - 1),
                    TrackH / 2, Color.FromArgb(58, 66, 98), 1f);

            int knob = TrackH - 6;
            int knobX = on ? track.Right - knob - 3 : track.X + 3;
            using (SolidBrush kb = new SolidBrush(Enabled ? Color.White : Theme.Muted))
                g.FillEllipse(kb, new Rectangle(knobX, trackY + 3, knob, knob));

            Rectangle textRect = new Rectangle(track.Right + 10, 0, Width - track.Right - 10, Height);
            TextRenderer.DrawText(g, Text, Font, textRect, Enabled ? ForeColor : Theme.Muted,
                TextFormatFlags.VerticalCenter | TextFormatFlags.Left | TextFormatFlags.EndEllipsis);

            if (Focused && ShowFocusCues)
                Theme.DrawRoundBorder(g, new Rectangle(0, trackY - 3, TrackW - 1, TrackH + 5),
                    (TrackH + 5) / 2, Theme.Focus, 1.5f);
        }

        protected override void OnCheckedChanged(EventArgs e)
        {
            base.OnCheckedChanged(e);
            Invalidate();
        }

        protected override void OnEnabledChanged(EventArgs e)
        {
            base.OnEnabledChanged(e);
            Invalidate();
        }

        protected override void OnGotFocus(EventArgs e) { base.OnGotFocus(e); Invalidate(); }
        protected override void OnLostFocus(EventArgs e) { base.OnLostFocus(e); Invalidate(); }
    }
}
''')

# ---------------- Form1.Theme.cs (partial) ----------------
new_file(r"Form1.Theme.cs", r'''using System;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.IO;
using System.Linq;
using System.Windows.Forms;
using FNFBot20.UI;

namespace FNFBot20
{
    // Main window layout and styling. Bot, directory and parsing logic stays in Form1.cs and Bot\.
    public partial class Form1
    {
        private const int WinW = 980;
        private const int WinH = 700;
        private const int Pad = 16;
        private const int HeaderH = 48;
        private const int LogCapChars = 200000;
        private const string DirPlaceholder = "FNF Game Directory (ex: C:/Users/user/Documents/FNF)";

        private enum LogLevel { Info, Success, Warn, Error }

        private ToolTip tip;
        private Button btnMin;
        private Label lblSongs;
        private Label lblPlayfield;
        private Panel pnlTree;
        private Panel pnlStatus;
        private Label lblStatusDot;
        private Label lblStatus;
        private Panel pnlDirWrap;
        private bool dirFocused;
        private Panel pnlDrawer;
        private Label lblLogs;
        private Button btnCopyLog;
        private Button btnClearLog;
        private Button btnToggleLogs;
        private Panel pnlEmpty;
        private Panel pnlEmptyIcon;
        private Label lblEmptyTitle;
        private Label lblEmptyBody;
        private Label lblEmptyDir;
        private Label lblEmptyHint;
        private bool chartLoaded;
        private bool logsCollapsed;

        // ---------- theme wiring, called once from the constructor ----------

        private void ApplyTheme()
        {
            tip = new ToolTip();
            ClientSize = new Size(WinW, WinH);
            BackColor = Theme.AppBg;
            ForeColor = Theme.Text;
            Font = Theme.Ui(9F);

            // header: wordmark, REWRITE pill, telemetry chips, window buttons
            pnlTop.BackColor = Theme.Surface;
            pnlTop.Location = Point.Empty;
            pnlTop.Size = new Size(WinW, HeaderH);

            pnlLogo.BackgroundImage = null;
            pnlLogo.Location = new Point(Pad, 10);
            pnlLogo.Size = new Size(88, 28);
            pnlLogo.Paint += (s, e) => TextRenderer.DrawText(e.Graphics, "FNFBOT",
                Theme.Ui(12F, FontStyle.Bold), new Point(0, 3), Theme.Text);

            lblVer.Text = "REWRITE";
            lblVer.Font = Theme.Ui(7F, FontStyle.Bold);
            lblVer.ForeColor = Color.White;
            lblVer.BackColor = Theme.Accent;
            lblVer.TextAlign = ContentAlignment.MiddleCenter;
            lblVer.Location = new Point(106, 14);
            lblVer.Size = new Size(76, 20);
            Theme.SetRound(lblVer, 6);

            StyleChip(label2, new Point(582, 13), new Size(130, 22));
            StyleChip(label1, new Point(720, 13), new Size(150, 22));
            label2.MouseDown += label1_MouseDown;   // chips drag the window, like the header

            Theme.StyleButton(button1, Theme.Surface, Theme.Danger, Theme.DangerDn, Theme.Text, 0);
            button1.Font = Theme.Ui(9F, FontStyle.Bold);
            button1.TabStop = false;
            button1.Location = new Point(WinW - 46, 0);
            button1.Size = new Size(46, HeaderH);
            button1.BringToFront();
            tip.SetToolTip(button1, "Close");

            btnMin = new Button();
            btnMin.Text = "\u2013";
            btnMin.Font = Theme.Ui(11F);
            btnMin.TabStop = false;
            btnMin.Location = new Point(WinW - 92, 0);
            btnMin.Size = new Size(46, HeaderH);
            Theme.StyleButton(btnMin, Theme.Surface, Theme.Elevated, Theme.Track, Theme.Text, 0);
            btnMin.Click += (s, e) => WindowState = FormWindowState.Minimized;
            pnlTop.Controls.Add(btnMin);
            tip.SetToolTip(btnMin, "Minimize");

            // sub-bar: Render Notes switch and the status pill
            checkBox1.BackColor = Theme.AppBg;
            checkBox1.ForeColor = Theme.Text;
            checkBox1.Font = Theme.Ui(9.5F);
            checkBox1.Location = new Point(Pad, 60);
            checkBox1.Size = new Size(150, 24);
            tip.SetToolTip(checkBox1, "Draw incoming notes on the playfield");

            pnlStatus = new Panel();
            Theme.Card(pnlStatus, Theme.Elevated, 8);
            pnlStatus.Location = new Point(184, 56);
            pnlStatus.Size = new Size(WinW - 184 - Pad, 28);
            Controls.Add(pnlStatus);
            lblStatusDot = MakeLabel(pnlStatus, "\u2022", new Point(10, 0), new Size(14, 28),
                Theme.Ui(12F, FontStyle.Bold), Theme.Muted, ContentAlignment.MiddleCenter);
            lblStatus = MakeLabel(pnlStatus, "Ready", new Point(28, 0), new Size(WinW - 184 - Pad - 40, 28),
                Theme.Ui(9.5F), Theme.Text, ContentAlignment.MiddleLeft);

            // body: song tree (left) and playfield (right)
            lblSongs = MakeLabel(this, "SONGS", new Point(Pad, 102), new Size(260, 16),
                Theme.Ui(7.5F, FontStyle.Bold), Theme.Muted, ContentAlignment.MiddleLeft);
            lblPlayfield = MakeLabel(this, "PLAYFIELD", new Point(292, 102), new Size(300, 16),
                Theme.Ui(7.5F, FontStyle.Bold), Theme.Muted, ContentAlignment.MiddleLeft);

            pnlTree = new Panel();
            Theme.Card(pnlTree, Theme.Surface, 10);
            Controls.Add(pnlTree);
            pnlTree.Controls.Add(treSngSelect);
            treSngSelect.BorderStyle = BorderStyle.None;
            treSngSelect.BackColor = Theme.Surface;
            treSngSelect.ForeColor = Theme.Text;
            treSngSelect.Font = Theme.Ui(9F);
            treSngSelect.DrawMode = TreeViewDrawMode.OwnerDrawText;
            treSngSelect.DrawNode += DrawSongNode;
            treSngSelect.ItemHeight = 22;
            treSngSelect.ShowLines = false;
            treSngSelect.FullRowSelect = true;
            treSngSelect.HideSelection = false;

            Theme.Card(pnlPlayField, Theme.Stage, 10);

            pnlEmpty = new Panel();
            Theme.Card(pnlEmpty, Theme.Stage, 10);
            Controls.Add(pnlEmpty);
            pnlEmptyIcon = new Panel();
            pnlEmptyIcon.Size = new Size(56, 56);
            pnlEmptyIcon.BackColor = Theme.Stage;
            pnlEmptyIcon.Paint += PaintEmptyIcon;
            pnlEmpty.Controls.Add(pnlEmptyIcon);
            lblEmptyTitle = MakeLabel(pnlEmpty, "No chart loaded", Point.Empty, Size.Empty,
                Theme.Ui(13F, FontStyle.Bold), Theme.Text, ContentAlignment.MiddleCenter);
            lblEmptyBody = MakeLabel(pnlEmpty,
                "Set your FNF game folder, click Check Dir, then double-click a song to load its chart.",
                Point.Empty, Size.Empty, Theme.Ui(9.5F), Theme.Muted, ContentAlignment.TopCenter);
            lblEmptyBody.AutoEllipsis = false;
            lblEmptyDir = MakeLabel(pnlEmpty, "No game folder set", Point.Empty, Size.Empty,
                Theme.Ui(9F), Theme.Muted, ContentAlignment.MiddleCenter);
            lblEmptyHint = MakeLabel(pnlEmpty, "F1 start / stop  \u00B7  F2 / F3 adjust offset", Point.Empty, Size.Empty,
                Theme.Mono(8.5F), Theme.Muted, ContentAlignment.MiddleCenter);
            pnlEmpty.BringToFront();

            // directory bar: path input + Check Dir
            pnlDirWrap = new Panel();
            Theme.Card(pnlDirWrap, Theme.Elevated, 10, () => dirFocused ? Theme.Focus : Theme.Hairline);
            Controls.Add(pnlDirWrap);
            pnlDirWrap.Controls.Add(txtbxDir);
            pnlDirWrap.Controls.Add(button2);

            txtbxDir.BackColor = Theme.Elevated;
            txtbxDir.Font = Theme.Mono(9.5F);
            txtbxDir.ForeColor = txtbxDir.Text == DirPlaceholder ? Theme.Muted : Theme.Text;
            txtbxDir.TextChanged += (s, e) => txtbxDir.ForeColor = txtbxDir.Text == DirPlaceholder ? Theme.Muted : Theme.Text;
            txtbxDir.GotFocus += (s, e) => { dirFocused = true; pnlDirWrap.Invalidate(); };
            txtbxDir.LostFocus += (s, e) => { dirFocused = false; pnlDirWrap.Invalidate(); };
            txtbxDir.KeyDown += (s, e) =>
            {
                if (e.KeyCode == Keys.Enter) { e.SuppressKeyPress = true; button2.PerformClick(); }
                else if (e.KeyCode == Keys.Escape) { e.SuppressKeyPress = true; treSngSelect.Focus(); }
            };

            Theme.StyleButton(button2, Theme.Accent, Theme.AccentHi, Theme.AccentDn, Color.White, 8);
            button2.Font = Theme.Ui(9F, FontStyle.Bold);
            Theme.FocusRing(button2, 8);
            tip.SetToolTip(button2, "Check the game folder for songs (Enter)");

            // log drawer: header with Copy / Clear / Hide, then the console
            pnlDrawer = new Panel();
            Theme.Card(pnlDrawer, Theme.Surface, 10);
            Controls.Add(pnlDrawer);
            lblLogs = MakeLabel(pnlDrawer, "LOGS", new Point(12, 0), new Size(60, 34),
                Theme.Ui(7.5F, FontStyle.Bold), Theme.Muted, ContentAlignment.MiddleLeft);
            btnToggleLogs = MakeButton(pnlDrawer, "Hide", "Collapse or expand the log");
            btnClearLog = MakeButton(pnlDrawer, "Clear", "Clear the log");
            btnCopyLog = MakeButton(pnlDrawer, "Copy", "Copy the whole log to the clipboard");
            btnToggleLogs.Click += (s, e) => ToggleLogs();
            btnClearLog.Click += (s, e) => rchConsole.Clear();
            btnCopyLog.Click += (s, e) => CopyLog();

            pnlDrawer.Controls.Add(rchConsole);
            rchConsole.BackColor = Theme.Surface;
            rchConsole.ForeColor = Theme.LogText;
            rchConsole.BorderStyle = BorderStyle.None;
            rchConsole.Font = Theme.Mono(8.5F);

            LayoutAll();
            UpdateEmptyDir();
        }

        private Button MakeButton(Control parent, string text, string tipText)
        {
            Button b = new Button();
            b.Text = text;
            b.Size = new Size(64, 24);
            b.Font = Theme.Ui(8.5F);
            Theme.StyleButton(b, Theme.Elevated, Theme.Track, Theme.Hairline, Theme.LogText, 6);
            Theme.FocusRing(b, 6);
            parent.Controls.Add(b);
            tip.SetToolTip(b, tipText);
            return b;
        }

        private static Label MakeLabel(Control parent, string text, Point location, Size size, Font font,
                                       Color fore, ContentAlignment align)
        {
            Label l = new Label();
            l.Text = text;
            l.Location = location;
            l.Size = size;
            l.Font = font;
            l.ForeColor = fore;
            l.BackColor = Color.Transparent;
            l.TextAlign = align;
            l.AutoEllipsis = true;
            parent.Controls.Add(l);
            return l;
        }

        private static void StyleChip(Label l, Point location, Size size)
        {
            l.AutoSize = false;
            l.Location = location;
            l.Size = size;
            l.Font = Theme.Mono(8.5F);
            l.ForeColor = Theme.Text;
            l.BackColor = Theme.Elevated;
            l.TextAlign = ContentAlignment.MiddleCenter;
            l.AutoEllipsis = false;
            Theme.SetRound(l, 6);
        }

        // Fixed layout, top to bottom: header, status bar, body, directory bar, log drawer.
        private void LayoutAll()
        {
            int drawerH = logsCollapsed ? 34 : 136;
            int drawerTop = WinH - Pad - drawerH;
            int dirTop = drawerTop - 12 - 40;
            int bodyTop = 122;
            int bodyH = (dirTop - 12) - bodyTop;
            int treeW = 260;
            int playX = Pad + treeW + 16;
            int playW = WinW - Pad - playX;

            pnlTree.Bounds = new Rectangle(Pad, bodyTop, treeW, bodyH);
            treSngSelect.Bounds = new Rectangle(6, 6, treeW - 12, bodyH - 12);
            pnlPlayField.Bounds = new Rectangle(playX, bodyTop, playW, bodyH);
            pnlEmpty.Bounds = pnlPlayField.Bounds;
            LayoutEmpty();

            pnlDirWrap.Bounds = new Rectangle(Pad, dirTop, WinW - 2 * Pad, 40);
            int dw = pnlDirWrap.Width;
            txtbxDir.Bounds = new Rectangle(12, 11, dw - 12 - 12 - 120 - 8, 18);
            button2.Bounds = new Rectangle(dw - 12 - 120, 6, 120, 28);

            pnlDrawer.Bounds = new Rectangle(Pad, drawerTop, WinW - 2 * Pad, drawerH);
            int w = pnlDrawer.Width;
            btnToggleLogs.Location = new Point(w - 12 - 64, 5);
            btnClearLog.Location = new Point(btnToggleLogs.Left - 8 - 64, 5);
            btnCopyLog.Location = new Point(btnClearLog.Left - 8 - 64, 5);
            rchConsole.Bounds = new Rectangle(1, 34, w - 2, drawerH - 35);
            rchConsole.Visible = !logsCollapsed;
        }

        private void LayoutEmpty()
        {
            int cx = pnlEmpty.Width / 2;
            int cy = pnlEmpty.Height / 2;
            pnlEmptyIcon.Location = new Point(cx - 28, cy - 112);
            lblEmptyTitle.Bounds = new Rectangle(cx - 220, cy - 44, 440, 26);
            lblEmptyBody.Bounds = new Rectangle(cx - 220, cy - 14, 440, 40);
            lblEmptyDir.Bounds = new Rectangle(cx - 220, cy + 36, 440, 20);
            lblEmptyHint.Bounds = new Rectangle(cx - 220, cy + 70, 440, 20);
        }

        private void PaintEmptyIcon(object sender, PaintEventArgs e)
        {
            Panel p = (Panel)sender;
            Rectangle r = new Rectangle(0, 0, p.Width - 1, p.Height - 1);
            Theme.FillRound(e.Graphics, r, 14, Theme.Elevated);
            Theme.DrawRoundBorder(e.Graphics, r, 14, Theme.Hairline, 1f);
            PointF[] play = { new PointF(22, 17), new PointF(22, 39), new PointF(40, 28) };
            e.Graphics.SmoothingMode = SmoothingMode.AntiAlias;
            using (SolidBrush b = new SolidBrush(Theme.Accent))
                e.Graphics.FillPolygon(b, play);
        }

        private void DrawSongNode(object sender, DrawTreeNodeEventArgs e)
        {
            e.DrawDefault = false;
            bool selected = (e.State & TreeNodeStates.Selected) != 0;
            bool group = e.Node.Nodes.Count > 0 || e.Node.Parent == null;
            Rectangle row = new Rectangle(e.Bounds.X - 2, e.Bounds.Y,
                treSngSelect.ClientSize.Width - e.Bounds.X + 2, e.Bounds.Height);

            using (SolidBrush bg = new SolidBrush(selected ? Color.FromArgb(38, 44, 80) : Theme.Surface))
                e.Graphics.FillRectangle(bg, row);
            if (selected)
            {
                using (SolidBrush bar = new SolidBrush(Theme.Accent))
                    e.Graphics.FillRectangle(bar, 0, row.Y, 3, row.Height);
            }

            Color fore = (selected || group) ? Theme.Text : Theme.Muted;
            TextRenderer.DrawText(e.Graphics, e.Node.Text, group ? Theme.NodeGroup : Theme.NodeLeaf,
                new Point(e.Bounds.X + 4, e.Bounds.Y + 3), fore);
        }

        // ---------- status, log drawer ----------

        // Called from WriteToConsole. Appends a colour-coded line and updates the status pill.
        private void AppendLog(string text)
        {
            if (InvokeRequired)
            {
                BeginInvoke(new Action<string>(AppendLog), text);
                return;
            }

            string message = (text ?? "").TrimEnd();
            string stamp = DateTime.Now.ToShortTimeString();
            LogLevel level = LevelOf(message);

            if (rchConsole.TextLength > LogCapChars)
                TrimLog();

            rchConsole.SelectionStart = rchConsole.TextLength;
            rchConsole.SelectionLength = 0;
            rchConsole.SelectionColor = Theme.Muted;
            rchConsole.AppendText("[" + stamp + "] ");
            rchConsole.SelectionStart = rchConsole.TextLength;
            rchConsole.SelectionColor = ColorOf(level);
            rchConsole.AppendText(message + "\n");
            rchConsole.SelectionColor = rchConsole.ForeColor;
            rchConsole.ScrollToCaret();

            string firstLine = message.Split('\n')[0];
            lblStatusDot.ForeColor = ColorOf(level);
            lblStatus.Text = "[" + stamp + "]  " + firstLine;
            tip.SetToolTip(lblStatus, message);
        }

        private static LogLevel LevelOf(string text)
        {
            string t = text ?? "";
            if (t.IndexOf("exception", StringComparison.OrdinalIgnoreCase) >= 0 ||
                t.IndexOf("failed", StringComparison.OrdinalIgnoreCase) >= 0)
                return LogLevel.Error;
            if (t.IndexOf("warning", StringComparison.OrdinalIgnoreCase) >= 0 ||
                t.IndexOf("does not exist", StringComparison.OrdinalIgnoreCase) >= 0 ||
                t.IndexOf("not found", StringComparison.OrdinalIgnoreCase) >= 0)
                return LogLevel.Warn;
            if (t.IndexOf("completed", StringComparison.OrdinalIgnoreCase) >= 0 ||
                t.IndexOf("found!", StringComparison.OrdinalIgnoreCase) >= 0)
                return LogLevel.Success;
            return LogLevel.Info;
        }

        private static Color ColorOf(LogLevel level)
        {
            if (level == LogLevel.Success) return Theme.Success;
            if (level == LogLevel.Warn) return Theme.Warn;
            if (level == LogLevel.Error) return Theme.Danger;
            return Theme.LogText;
        }

        // Drops the older half of the log, cut at a line break, so the console stays responsive.
        private void TrimLog()
        {
            string all = rchConsole.Text;
            int cut = all.Length / 2;
            int nl = all.IndexOf('\n', cut);
            if (nl >= 0) cut = nl + 1;
            rchConsole.Select(0, cut);
            rchConsole.SelectedText = "";
        }

        private void CopyLog()
        {
            if (rchConsole.TextLength == 0) return;
            try { Clipboard.SetText(rchConsole.Text); }
            catch (Exception) { }   // clipboard can be locked by another app
        }

        private void ToggleLogs()
        {
            logsCollapsed = !logsCollapsed;
            btnToggleLogs.Text = logsCollapsed ? "Show" : "Hide";
            LayoutAll();
        }

        // ---------- directory check: busy state and empty-state status ----------

        private void SetCheckBusy(bool busy)
        {
            button2.Enabled = !busy;
            button2.Text = busy ? "Checking..." : "Check Dir";
            button2.BackColor = busy ? Theme.Track : Theme.Accent;
            button2.Cursor = busy ? Cursors.WaitCursor : Cursors.Hand;
            button2.Refresh();
            if (!busy)
                UpdateEmptyDir();
        }

        private void UpdateEmptyDir()
        {
            string dir = txtbxDir.Text.Trim();
            if (dir.Length == 0 || dir == DirPlaceholder)
                SetDirStatus("No game folder set", Theme.Muted);
            else if (!Directory.Exists(dir))
                SetDirStatus("Folder not found. Check the path above.", Theme.Warn);
            else
            {
                int songs = CountSongNodes();
                if (songs == 0)
                    SetDirStatus("No songs found in this folder", Theme.Warn);
                else
                    SetDirStatus(songs + (songs == 1 ? " song" : " songs") + " ready. Double-click one to load its chart.",
                        Theme.Success);
            }
        }

        private void SetDirStatus(string text, Color color)
        {
            lblEmptyDir.Text = text;
            lblEmptyDir.ForeColor = color;
        }

        // Counts song folders, including those inside the Mods node.
        private int CountSongNodes()
        {
            int count = 0;
            foreach (TreeNode top in treSngSelect.Nodes)
            {
                if (top.Name == "mods")
                    count += top.Nodes.Cast<TreeNode>().Sum(m => m.Nodes.Count);
                else
                    count++;
            }
            return count;
        }
    }
}
''')

# ---------------- edits to existing files ----------------
p = os.path.join(APP, "Form1.cs")
t, bom, crlf = rd(p)
t = rep(t, "            InitializeComponent();\n", "            InitializeComponent();\n            ApplyTheme();\n", "ctor")
t = rep(t, r'''            console.Text += "[" + DateTime.Now.ToShortTimeString() + "] " + text + "\n";''' + "\n",
        "            if (instance != null)\n                instance.AppendLog(text);\n", "WriteToConsole")
t = rep(t, "        private void button2_Click(object sender, EventArgs e)\n        {\n            if (!Directory.Exists(txtbxDir.Text))\n",
'''        private void button2_Click(object sender, EventArgs e)
        {
            SetCheckBusy(true);
            try
            {
                CheckDirectory();
            }
            finally
            {
                SetCheckBusy(false);
            }
        }

        private void CheckDirectory()
        {
            if (!Directory.Exists(txtbxDir.Text))
''', "check dir split")
t = rep(t, "        public void Play()\n        {\n",
        "        public void Play()\n        {\n            chartLoaded = true;\n            pnlEmpty.Visible = false;\n", "play")
wr(p, t, bom, crlf)
print("Form1.cs patched")

p = os.path.join(APP, "Form1.Designer.cs")
t, bom, crlf = rd(p)
t = rep(t, "            this.checkBox1 = new System.Windows.Forms.CheckBox();\n",
        "            this.checkBox1 = new FNFBot20.UI.ToggleSwitch();\n", "designer new")
t, n = re.subn(r"private System\.Windows\.Forms\.CheckBox checkBox1;", "private FNFBot20.UI.ToggleSwitch checkBox1;", t)
assert n == 1, "designer field"
wr(p, t, bom, crlf)
print("Designer patched")

r = subprocess.run(["dotnet", "build", SLN, "-c", "Release", "--no-incremental", "-nologo"],
                   capture_output=True, text=True, cwd=ROOT)
out = r.stdout + r.stderr
open(os.path.join(ROOT, "ui_build_Release.log"), "w", encoding="utf-8").write(out)
summary = [l.strip() for l in out.splitlines() if re.search(r"(Build succeeded|Build FAILED|Warning\(s\)|Error\(s\))", l)]
print("Release exit=%d | %s" % (r.returncode, " / ".join(summary)))
for l in out.splitlines():
    if ": error " in l or ": warning " in l:
        print("  ", l.strip()[:260])
