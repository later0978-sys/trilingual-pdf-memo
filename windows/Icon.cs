using System;
using System.Drawing;
using System.Drawing.Imaging;
using System.Drawing.Drawing2D;
using System.IO;
class BookIcon {
    static void Main(){
        using(Bitmap image=new Bitmap(256,256))
        using(Graphics g=Graphics.FromImage(image))
        using(MemoryStream png=new MemoryStream()){
            g.SmoothingMode=SmoothingMode.AntiAlias;
            using(GraphicsPath p=new GraphicsPath()){
                for(int i=0;i<4;i++)p.AddArc(new[]{6,166,166,6}[i],new[]{6,6,166,166}[i],84,84,180+i*90,90);
                p.CloseFigure();
                using(var fill=new SolidBrush(Color.FromArgb(18,48,77)))g.FillPath(fill,p);
            }
            using(var brush=new SolidBrush(Color.FromArgb(106,232,207)))
                g.FillPolygon(brush,new[]{new Point(136,80),new Point(218,58),new Point(218,174),new Point(136,196)});
            g.FillPolygon(Brushes.White,new[]{new Point(120,80),new Point(38,58),new Point(38,174),new Point(120,196)});
            image.Save(png,ImageFormat.Png);
            using(var f=new BinaryWriter(File.Create("dist/Book.ico"))){
                f.Write((short)0);f.Write((short)1);f.Write((short)1);
                f.Write(0);f.Write((short)1);f.Write((short)32);f.Write((int)png.Length);f.Write(22);
                f.Write(png.ToArray());
            }
        }
    }
}
