// Trilingual PDF Memo - self-contained Windows desktop reader (.NET Framework 4.8).
using System;
using System.Collections.Generic;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.Drawing.Text;
using System.IO;
using System.IO.Compression;
using System.Linq;
using System.Media;
using System.Reflection;
using System.Runtime.InteropServices;
using System.Text;
using System.Windows.Forms;
using System.Diagnostics;

[assembly:AssemblyTitle("三語詞彙表")]
[assembly:AssemblyVersion("1.0.0.0")]
[assembly:AssemblyProduct("Trilingual PDF Memo")]

sealed class Word {
    public Rectangle Box;
    public string Lang, Text, File, Key;
    public Word(string line) {
        var p=line.Split('\t');
        Box=Rectangle.FromLTRB(int.Parse(p[0]),int.Parse(p[1]),int.Parse(p[2]),int.Parse(p[3]));
        Lang=p[4]; Text=p[5]; File=p[6]; Key=Fold(Text);
    }
    public static string Fold(string s) {
        var b=new StringBuilder();
        foreach(char ch in s.Normalize(NormalizationForm.FormKC).ToLowerInvariant()) {
            if(!char.IsWhiteSpace(ch)) b.Append(ch>='ァ' && ch<='ヶ' ? (char)(ch-96) : ch);
        }
        return b.ToString();
    }
    public string Flag { get {return Lang=="ja"?"日":Lang=="en"?"英":"中";} }
}

sealed class Reader : Form {
    [DllImport("user32.dll")] static extern bool SetProcessDPIAware();
    [DllImport("user32.dll")] static extern bool SetWindowPos(IntPtr w, IntPtr after, int x,int y,int cx,int cy,uint flags);
    [DllImport("user32.dll")] static extern bool ReleaseCapture();
    [DllImport("user32.dll")] static extern IntPtr SendMessage(IntPtr h,int m,IntPtr w,IntPtr l);
    [DllImport("user32.dll")] static extern IntPtr FindWindow(string cls,string name);
    [DllImport("user32.dll")] static extern bool PostMessage(IntPtr h,int m,IntPtr w,IntPtr l);
    [DllImport("user32.dll",EntryPoint="SendMessageW",CharSet=CharSet.Unicode)] static extern IntPtr SetCue(IntPtr h,int msg,IntPtr display,string hint);
    const string Caption="三語詞彙表 · Trilingual PDF Memo";
    readonly string dataDir=Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData),"TrilingualPdfMemo");
    readonly ZipArchive book;
    readonly List<Bitmap> strips=new List<Bitmap>();
    readonly List<Word> words=new List<Word>();
    readonly Timer tick=new Timer{Interval=15};
    readonly TextBox field=new TextBox();
    readonly NotifyIcon tray=new NotifyIcon();
    readonly ContextMenuStrip menu=new ContextMenuStrip();
    readonly SoundPlayer audio=new SoundPlayer();
    Stream currentSound;
    List<Word> found=new List<Word>();
    Word selected;
    int height,offset,goal,grab=-1,match,age,hover=-1;
    int width=650;
    const int Header=106,Footer=48,Pad=14,Row=42;
    bool dropping,testing;
    Rectangle scroll,thumb;
    string notice="";
    static readonly Color Navy=Color.FromArgb(18,48,77),Teal=Color.FromArgb(106,232,207),
        Ink=Color.FromArgb(20,53,82),Muted=Color.FromArgb(73,104,126),Light=Color.FromArgb(238,245,249);
    int View {get{return ClientSize.Height-Header-Footer;}}
    int BottomY {get{return ClientSize.Height-Footer;}}
    double ScaleDoc {get{return width/1100.0;}}
    int Limit {get{return Math.Max(0,(int)Math.Round(height*ScaleDoc)-View);}}
    int Clamp(int value) {return Math.Max(0,Math.Min(Limit,value));}
    int Page {get{return offset==Limit?Pages:(int)Math.Floor((offset/ScaleDoc+1)/1500)+1;}}
    int Pages {get{return strips.Count;}}
    static int Round(double x){return (int)Math.Round(x);}
    string StatePath {get{return Path.Combine(dataDir,"position.txt");}}

    static int MainCore(string[] args) {
        SetProcessDPIAware();
        Application.EnableVisualStyles();
        Application.SetCompatibleTextRenderingDefault(false);
        bool test=false;
        if(!test){
            var window=FindWindow(null,Caption);
            if(window!=IntPtr.Zero){
                PostMessage(window,args.Contains("--exit")?16:0x8001,IntPtr.Zero,IntPtr.Zero);
                return 0;
            }
            if(args.Contains("--exit"))return 0;
        }
        using(var form=new Reader(test)){
            Application.Run(form);
        }
        return Environment.ExitCode;
    }

    [STAThread] public static int Main(string[] args) {
        try{return MainCore(args);}
        catch(Exception e){MessageBox.Show(e.Message,Caption,MessageBoxButtons.OK,MessageBoxIcon.Error);return 1;}
    }
    protected override CreateParams CreateParams {
        get{var p=base.CreateParams;p.ExStyle|=0x80;return p;}
    }
    protected override void WndProc(ref Message m){
        if(m.Msg==0x8001){Reveal();return;}
        base.WndProc(ref m);
    }
    void Lower(){
        if(!testing && !IsDisposed && IsHandleCreated && !menu.Visible)
            SetWindowPos(Handle,(IntPtr)1,0,0,0,0,0x13);
    }
    void Reveal(){Show();WindowState=FormWindowState.Normal;BringToFront();Activate();}
    public Reader(bool test) {
        testing=test;
        Text=test?"Memo Preview":Caption;
        Icon=Icon.ExtractAssociatedIcon(Application.ExecutablePath);
        StartPosition=FormStartPosition.Manual;
        FormBorderStyle=FormBorderStyle.None;
        AutoScaleMode=AutoScaleMode.None;
        DoubleBuffered=true;BackColor=Color.White;KeyPreview=true;
        var asm=Assembly.GetExecutingAssembly();
        book=new ZipArchive(asm.GetManifestResourceStream("book.zip"),ZipArchiveMode.Read);
        using(var r=new StreamReader(book.GetEntry("words.tsv").Open(),Encoding.UTF8)) {
            string line;
            while((line=r.ReadLine())!=null)words.Add(new Word(line));
        }
        for(int i=1;;i++){
            var e=book.GetEntry(i+".png"); if(e==null)break;
            using(var stream=e.Open()) using(var im=Image.FromStream(stream)){
                strips.Add(new Bitmap(im));height+=im.Height;
            }
        }
        int y=0;
        var area=Screen.PrimaryScreen.WorkingArea;
        if(!testing && File.Exists(StatePath)){
            try{
                var p=File.ReadAllLines(StatePath);
                width=int.Parse(p[0]);y=int.Parse(p[1]);
                Location=new Point(int.Parse(p[2]),int.Parse(p[3]));
            }catch{width=650;y=0;}
        }else Location=new Point(area.Left+10,area.Top+20);
        Fit(width);
        goal=offset=Clamp(Round(y*ScaleDoc));
        field.BorderStyle=BorderStyle.None;
        field.Font=new Font("Microsoft JhengHei UI",15,FontStyle.Regular,GraphicsUnit.Pixel);
        field.ForeColor=Ink;field.BackColor=Color.White;
        field.TextChanged+=delegate{Search();};
        field.GotFocus+=delegate{dropping=found.Count>0;Invalidate();};
        field.LostFocus+=delegate{dropping=false;Invalidate();};
        Controls.Add(field);
        SetCue(field.Handle,0x1501,(IntPtr)1,"搜尋中文、英文、日文或假名");
        menu.Font=new Font("Microsoft JhengHei UI",10);
        menu.Items.Add("搜尋詞彙     Ctrl + F",null,delegate{Reveal();field.Focus();field.SelectAll();});
        menu.Items.Add("開啟原始 PDF",null,delegate{OpenPdf();});
        menu.Items.Add("回到開頭",null,delegate{Jump(0);});
        menu.Items.Add("重設位置與大小",null,delegate{Location=new Point(Screen.PrimaryScreen.WorkingArea.Left+10,Screen.PrimaryScreen.WorkingArea.Top+20);Fit(650);});
        menu.Items.Add("關於與語音來源",null,delegate{
            MessageBox.Show(this,"三語詞彙表　1.0.0\n\n英文　Kokoro-82M  ·  af_heart\n日文　VOICEVOX:四国めたん\n\n隨附語音僅作詞彙點讀。分享或再授權時須遵守各音聲庫條款，保留日文署名並要求下游使用者遵守相同義務。\n\n拖曳標題列移動，Ctrl + 滾輪縮放。",Caption);
        });
        menu.Items.Add("使用說明與授權 ↗",null,delegate{Process.Start("https://github.com/later0978-sys/trilingual-pdf-memo#readme");});
        menu.Items.Add(new ToolStripSeparator());
        menu.Items.Add("退出詞彙表",null,delegate{Close();});
        if(!test){
            tray.Icon=Icon;tray.Text="三語詞彙表 · 點一下顯示";tray.ContextMenuStrip=menu;
            tray.MouseClick+=delegate(object sender,MouseEventArgs e){if(e.Button==MouseButtons.Left)Reveal();};
            tray.Visible=true;
        }
        tick.Tick+=delegate{
            if(offset!=goal){
                int delta=goal-offset;
                offset+=Math.Sign(delta)*(int)Math.Ceiling(Math.Abs(delta)*.24);
                Invalidate();
            }
            if(age>0 && --age==0){selected=null;notice="";Invalidate();}
        };
        tick.Start();
        Shown+=delegate{ActiveControl=null;Lower();};
        Deactivate+=delegate{dropping=false;Lower();};
        FormClosed+=delegate{
            tick.Stop();tray.Dispose();audio.Stop();audio.Dispose();
            if(currentSound!=null)currentSound.Dispose();
            if(!testing){
                try{
                    Directory.CreateDirectory(dataDir);
                    File.WriteAllLines(StatePath,new[]{width.ToString(),Round(goal/ScaleDoc).ToString(),Left.ToString(),Top.ToString()});
                }catch(IOException){}
            }
            foreach(var image in strips)image.Dispose();
            book.Dispose();
        };
    }
    void OpenPdf(){
        try{
            Directory.CreateDirectory(dataDir);
            var file=Path.Combine(dataDir,"vocabulary.pdf");
            using(var src=book.GetEntry("vocabulary.pdf").Open())using(var dest=File.Create(file))src.CopyTo(dest);
            Process.Start(file);
        }catch(Exception e){MessageBox.Show(this,e.Message,Caption);}
    }
    void Fit(int w){
        double y=goal/ScaleDoc;
        var area=Screen.FromPoint(Location).WorkingArea;
        width=Math.Min(Math.Max(480,w),Math.Min(area.Width,960));
        ClientSize=new Size(width,Math.Min(area.Height-24,Round(width*1.38)+Header+Footer));
        Location=new Point(Math.Max(area.Left,Math.Min(Left,area.Right-Width)),Math.Max(area.Top,Math.Min(Top,area.Bottom-Height)));
        field.SetBounds(52,69,width-160,24);
        goal=offset=Clamp(Round(y*ScaleDoc));Invalidate();
    }
    void Search(){
        string key=Word.Fold(field.Text);
        match=0;
        found=key.Length==0?new List<Word>():words.Where(x=>x.Key.Contains(key))
            .OrderBy(x=>x.Key==key?0:x.Key.StartsWith(key)?1:2).ThenBy(x=>x.Key.Length)
            .GroupBy(x=>x.Lang+"|"+x.Text+"|"+x.Box.Left+"|"+x.Box.Top/52).Select(x=>x.First()).ToList();
        dropping=found.Count>0;Invalidate();
    }
    void SelectResult(int i){
        if(i<0 || i>=found.Count)return;
        var x=found[i];
        dropping=false;ActiveControl=null;
        goal=offset=Clamp(Round((x.Box.Top+x.Box.Height/2)*ScaleDoc)-View/2);
        Pick(x,false);
    }
    void Pick(Word w,bool speak){
        selected=w;age=260;notice="";
        if(speak && w.File.Length>0){
            try{
                audio.Stop();
                if(currentSound!=null)currentSound.Dispose();
                currentSound=new MemoryStream();
                using(var src=book.GetEntry(w.File).Open())src.CopyTo(currentSound);
                currentSound.Position=0;
                audio.Stream=currentSound;audio.Load();audio.Play();
            }catch(Exception){notice="無法播放，請檢查音訊裝置";}
        }
        Invalidate();
    }
    void Jump(int n){goal=Clamp(n);selected=null;notice="";dropping=false;ActiveControl=null;Invalidate();}
    void Seek(int y){goal=offset=Clamp(Round((y-grab-scroll.Top)*1.0*Limit/Math.Max(1,scroll.Height-thumb.Height)));Invalidate();}
    int TopResult {get{return Math.Max(0,match-4);}}
    int ResultsHeight {get{return Math.Min(5,found.Count)*Row;}}
    protected override void OnKeyDown(KeyEventArgs e) {
        base.OnKeyDown(e);
        if(e.Control && e.KeyCode==Keys.F){field.Focus();field.SelectAll();}
        else if(e.KeyCode==Keys.Escape){field.Clear();ActiveControl=null;dropping=false;}
        else if(e.KeyCode==Keys.Enter && found.Count>0)SelectResult(match);
        else if(dropping && (e.KeyCode==Keys.Down || e.KeyCode==Keys.Up)){
            match=Math.Min(found.Count-1,Math.Max(0,match+(e.KeyCode==Keys.Down?1:-1)));Invalidate();
        }else if(e.KeyCode==Keys.PageDown)Jump(goal+View-30);
        else if(e.KeyCode==Keys.PageUp)Jump(goal-View+30);
        else return;
        e.SuppressKeyPress=true;
    }
    protected override void OnMouseWheel(MouseEventArgs e) {
        if((ModifierKeys & Keys.Control)!=0)Fit(width+Math.Sign(e.Delta)*50);
        else Jump(goal-Round(e.Delta*width/1400.0));
    }
    protected override void OnMouseMove(MouseEventArgs e){
        if(grab>=0){if(e.Button==MouseButtons.Left)Seek(e.Y);else grab=-1;return;}
        int k=e.Y>=Header && e.Y<BottomY ? 1 : 0;
        if(dropping && e.Y>=Header && e.Y<Header+ResultsHeight && e.X>16 && e.X<width-16){
            int hit=TopResult+(e.Y-Header)/Row;
            if(hit!=hover){hover=hit;Invalidate();}k=2;
        }else if(hover!=-1){hover=-1;Invalidate();}
        Cursor=k==1 && e.X>width-16?Cursors.SizeNS:e.Y<54 && e.X<width-208?Cursors.SizeAll:Cursors.Hand;
    }
    protected override void OnMouseUp(MouseEventArgs e){grab=-1;Capture=false;}
    protected override void OnMouseDown(MouseEventArgs e){
        int x=e.X,y=e.Y;
        if(e.Button==MouseButtons.Right){menu.Show(this,e.Location);return;}
        if(e.Button!=MouseButtons.Left)return;
        if(dropping && y>=Header && y<Header+ResultsHeight && x>16 && x<width-16){
            SelectResult(TopResult+(y-Header)/Row);return;
        }
        if(y>=54 && y<Header){
            if(x>width-56 && field.TextLength!=0)field.Clear();
            field.Focus();dropping=found.Count>0;Invalidate();return;
        }
        ActiveControl=null;dropping=false;
        if(y<54){
            if(x>=width-55)menu.Show(this,new Point(width-205,48));
            else if(x>=width-101)Fit(width+50);
            else if(x>=width-160)Fit(650);
            else if(x>=width-208)Fit(width-50);
            else{ReleaseCapture();SendMessage(Handle,0xA1,(IntPtr)2,IntPtr.Zero);}
            return;
        }
        if(y>=BottomY){
            if(x>width-58)Jump(Round(Page*1500*ScaleDoc));
            else if(x>width-170 && x<width-116)Jump(Round((Page-2)*1500*ScaleDoc));
            else if(selected!=null)Pick(selected,true);
            return;
        }
        if(x>width-18){
            grab=thumb.Contains(e.Location)?y-thumb.Top:thumb.Height/2;Capture=true;selected=null;Seek(y);return;
        }
        goal=offset;
        var word=words.FirstOrDefault(w=>w.Box.Contains((int)(x/ScaleDoc),(int)((y-Header+offset)/ScaleDoc)));
        if(word!=null)Pick(word,true);
        else{selected=null;Invalidate();}
    }

    static void Rect(Graphics g,Color c,int x,int y,int w,int h,int radius){
        int d=radius*2;
        using(var path=new GraphicsPath())using(var brush=new SolidBrush(c)){
            path.AddArc(x,y,d,d,180,90);path.AddArc(x+w-d,y,d,d,270,90);
            path.AddArc(x+w-d,y+h-d,d,d,0,90);path.AddArc(x,y+h-d,d,d,90,90);
            path.CloseFigure();g.FillPath(brush,path);
        }
    }
    static void LabelAt(Graphics g,string text,int x,int y,int w,int h,int size,Color color,bool bold=false,bool center=false){
        using(var f=new Font("Microsoft JhengHei UI",size,bold?FontStyle.Bold:FontStyle.Regular,GraphicsUnit.Pixel)){
            TextRenderer.DrawText(g,text,f,new Rectangle(x,y,w,h),color,TextFormatFlags.VerticalCenter|TextFormatFlags.EndEllipsis|TextFormatFlags.SingleLine|TextFormatFlags.NoPrefix|TextFormatFlags.NoPadding|(center?TextFormatFlags.HorizontalCenter:TextFormatFlags.Left));
        }
    }
    protected override void OnPaint(PaintEventArgs e){
        var g=e.Graphics;
        g.Clear(Color.White);
        g.SmoothingMode=SmoothingMode.AntiAlias;
        g.InterpolationMode=InterpolationMode.HighQualityBicubic;
        g.PixelOffsetMode=PixelOffsetMode.HighQuality;
        using(var brush=new SolidBrush(Navy))g.FillRectangle(brush,0,0,width,Header);
        using(var pen=new Pen(Teal,2)){
            g.DrawLines(pen,new[]{new Point(32,36),new Point(20,33),new Point(20,16),new Point(32,19),new Point(44,16),new Point(44,33),new Point(32,36),new Point(32,19)});
        }
        LabelAt(g,"三語詞彙表",58,0,125,54,20,Color.White,true);
        LabelAt(g,"EN  /  JP  /  中文",177,1,117,54,13,Teal,true);
        LabelAt(g,Round(width*100.0/650)+"%",width-161,0,60,54,14,Color.White,true,true);
        using(var p=new Pen(Color.White,1.7f)){
            foreach(var x in new[]{width-183,width-80})g.DrawLine(p,x-6,27,x+6,27);
            g.DrawLine(p,width-80,21,width-80,33);
            g.DrawLine(Pens.SlateGray,width-54,18,width-54,36);
            for(int x=width-37;x<=width-19;x+=8)g.FillEllipse(Brushes.White,x,25,4,4);
        }
        Rect(g,Color.White,Pad,58,width-2*Pad,37,8);
        using(var p=new Pen(Muted,1.7f)){
            g.DrawEllipse(p,28,69,12,12);g.DrawLine(p,38,79,44,85);
        }
        if(field.TextLength==0){
            LabelAt(g,"Ctrl + F",width-94,58,70,37,13,Muted,false,true);
        }else{
            LabelAt(g,found.Count+" 筆",width-106,58,54,37,13,Muted,false,true);
            LabelAt(g,"×",width-53,57,36,37,20,Ink,false,true);
        }
        var state=g.Save();
        g.SetClip(new Rectangle(0,Header,width,View));
        int baseY=0;
        foreach(var page in strips){
            int top=Header+Round(baseY*ScaleDoc)-offset;
            baseY+=page.Height;
            int bot=Header+Round(baseY*ScaleDoc)-offset;
            if(bot<=Header || top>=BottomY)continue;
            g.DrawImage(page,new Rectangle(0,top,width,bot-top),0,0,1100,page.Height,GraphicsUnit.Pixel);
        }
        if(selected!=null){
            var b=selected.Box;
            int x=Round(b.Left*ScaleDoc),y=Header+Round(b.Top*ScaleDoc)-offset;
            int w=Round(b.Width*ScaleDoc),h=Round(b.Height*ScaleDoc);
            Rect(g,Color.FromArgb(98,255,196,32),x+1,y-1,w-2,h+2,4);
            using(var pen=new Pen(Color.FromArgb(229,148,16),2))g.DrawRectangle(pen,x,y-1,w,h+2);
        }
        scroll=new Rectangle(width-14,Header+8,7,View-16);
        int length=Math.Max(38,Round(scroll.Height*View/(View+(double)Limit)));
        thumb=new Rectangle(scroll.X,scroll.Y+Round((scroll.Height-length)*(double)offset/Math.Max(1,Limit)),7,length);
        Rect(g,Light,scroll.X,scroll.Y,7,scroll.Height,3);
        Rect(g,Color.FromArgb(61,112,156),thumb.X,thumb.Y,7,length,3);
        g.Restore(state);
        using(var br=new SolidBrush(Light))g.FillRectangle(br,0,BottomY,width,Footer);
        int mid=BottomY+Footer/2;
        using(var pen=new Pen(Ink,1.9f)){
            g.DrawLines(pen,new[]{new Point(21,mid-3),new Point(25,mid-3),new Point(30,mid-8),new Point(30,mid+8),new Point(25,mid+3),new Point(21,mid+3),new Point(21,mid-3)});
            g.DrawArc(pen,28,mid-6,10,12,-55,110);g.DrawArc(pen,28,mid-10,15,20,-55,110);
            foreach(int dir in new[]{-1,1}){
                int x=width-86+dir*55;
                g.DrawLines(pen,new[]{new Point(x-dir*3,mid-6),new Point(x+dir*3,mid),new Point(x-dir*3,mid+6)});
            }
        }
        string line=selected==null?"點選英文、日文或假名聽發音":selected.Flag+"   "+selected.Text;
        LabelAt(g,notice==""?line:notice,56,BottomY,width-230,Footer,selected==null?14:16,Ink,selected!=null);
        LabelAt(g,Page+" / "+Pages,width-121,BottomY,70,Footer,14,Ink,true,true);
        if(dropping && found.Count>0){
            Rect(g,Color.FromArgb(45,0,20,50),14,Header+1,width-28,ResultsHeight+8,8);
            Rect(g,Color.White,14,Header-4,width-28,ResultsHeight+8,8);
            for(int i=TopResult;i<Math.Min(found.Count,TopResult+5);i++){
                int y=Header+(i-TopResult)*Row;
                var word=found[i];
                if(i==(hover>=0?hover:match))Rect(g,Color.FromArgb(220,246,242),20,y,width-40,Row,6);
                LabelAt(g,word.Flag,30,y,25,Row,13,Color.FromArgb(8,117,105),true,true);
                LabelAt(g,word.Text,66,y,width-196,Row,16,Ink,true);
                LabelAt(g,"第 "+(word.Box.Top/1500+1)+" 段",width-110,y,85,Row,13,Muted,false,true);
            }
        }
        g.DrawRectangle(Pens.LightSteelBlue,0,0,width-1,Height-1);
    }
}
