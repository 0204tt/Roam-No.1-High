# Red roof above a bank of trees, with the trail from the gate to the tower.
$ErrorActionPreference='Stop'
[void][System.Drawing.Bitmap].Assembly
[void][System.Drawing.PointF].Assembly
$refs=[System.AppDomain]::CurrentDomain.GetAssemblies()|Where-Object { $_.FullName -match 'System.Drawing|System.Private.Windows' } | ForEach-Object {$_.Location}
Add-Type -ReferencedAssemblies $refs -TypeDefinition @'
using System;
using System.IO;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.Drawing.Imaging;
public class TowerArt {
  Graphics g;
  static Color C(int c){return Color.FromArgb(255,(c>>16)&255,(c>>8)&255,c&255);}
  static PointF[] P(float[] v){
    PointF[] p=new PointF[v.Length/2];
    for(int i=0;i<p.Length;i++) p[i]=new PointF(v[2*i],v[2*i+1]);return p;
  }
  void poly(int c,params float[] v){using(var b=new SolidBrush(C(c)))g.FillPolygon(b,P(v));}
  void rect(int c,float x,float y,float w,float h){using(var b=new SolidBrush(C(c)))g.FillRectangle(b,x,y,w,h);}
  void circle(int c,int opacity,float x,float y,float r){using(var b=new SolidBrush(Color.FromArgb(opacity,C(c))))g.FillEllipse(b,x-r,y-r,2*r,2*r);}
  GraphicsPath round(float margin,float r){
     var p=new GraphicsPath();float end=256-margin-2*r;
     p.AddArc(margin,margin,r*2,r*2,180,90);p.AddArc(end,margin,r*2,r*2,270,90);
     p.AddArc(end,end,r*2,r*2,0,90);p.AddArc(margin,end,r*2,r*2,90,90);p.CloseFigure();return p;
  }
  void swoop(int col,float width,params float[] v){
    using(var pen=new Pen(C(col),width)){pen.StartCap=pen.EndCap=LineCap.Round;g.DrawBeziers(pen,P(v));}
  }
  Bitmap render(int n){
    bool fine=n>=48,mid=n>=32;
    int aa=n>=128?4:8;
    var small=new Bitmap(n,n,PixelFormat.Format32bppArgb);
    using(var large=new Bitmap(n*aa,n*aa,PixelFormat.Format32bppArgb))
    using(g=Graphics.FromImage(large)){
     g.SmoothingMode=SmoothingMode.AntiAlias;g.PixelOffsetMode=PixelOffsetMode.HighQuality;
     g.ScaleTransform(n*aa/256f,n*aa/256f);
     using(var mask=round(3,55)){
       using(var bg=new LinearGradientBrush(new Point(0,6),new Point(95,195),C(0x072c2e),C(0x367363))) g.FillPath(bg,mask);
       g.SetClip(mask);
     }
     int sunX=173,sunY=99;
     if(mid)for(int i=115;i>61;i-=2)circle(0xFFBD52,4,sunX,sunY,i);
     using(var sun=new LinearGradientBrush(new Point(110,37),new Point(110,160),C(0xffec9c),C(0xf69c4e)))
       g.FillEllipse(sun,sunX-60,sunY-60,120,120);
     // Profile of the distant campus
     if(fine){
       poly(0x8ba68a,-8,141,39,115,66,126,98,118,141,131,164,121,203,135,265,108,265,169,-8,169);
       poly(0x5e876d,-8,143,39,125,60,138,142,108,209,143,238,123,265,130,265,169,-8,169);
       swoop(0xffdf99,3.7f,34,73,40,72,45,75,48,79,50,73,55,68,61,67);
       swoop(0xffdf99,3f,57,95,60,94,64,95,67,98,70,93,73,91,77,90);
     }
     // Long brick wings; sunset catches each cornice
     rect(0x783c34,0,156,256,60);
     poly(0xbd4231,-5,150,114,123,238,141,265,163,115,151,-5,168);
     poly(0xf57542,102,123,231,135,263,154,113,146);
     poly(0xf1ba7c,-4,166,108,150,263,160,263,167,108,157,-4,172);
     if(mid)for(int i=0;i<5;i++){
       float x=13+i*16,y=171-i*1.8f;
       rect(0xffdfa5,x,y,9,17);rect(0xffc276,162+17*i,163+i*1.2f,10,18);
       if(fine){rect(0xffbc81,x,y+22,9,12);rect(0xffce91,162+17*i,185+i*1.2f,10,12);}
     }
     // Cream bell tower, shaded return, curtain glass
     poly(0xfff7d7,83,86,132,84,132,207,83,207);
     poly(0xe6b674,132,84,155,91,155,207,132,207);
     poly(0x144d47,95,126,120,126,120,203,95,203);
     if(mid){
       poly(0x276a5b,95,126,120,126,120,156,95,178);
       poly(0xb37c50,141,126,147,127,147,203,141,203);
       if(fine){rect(0x95bcb1,106,126,2.5f,73);for(int j=137;j<194;j+=12)rect(0x94b1a1,95,j,25,1.6f);}
     }
     rect(0x13453e,94,92,27,21);
     if(fine){rect(0x629382,94,92,27,5);rect(0xc3caac,106,92,2.6f,21);rect(0x174941,139,94,10,19);}
     poly(0xf9d592,78,117,132,117,159,119,159,125,132,123,78,123);
     rect(0xfffee8,78,116,54,6);
     // Roof is intentionally bright against the cool green sky
     if(fine){rect(0xffdda2,116,17,3,22);circle(0xffdfa2,255,117.5f,18,3.2f);}
     poly(0x8c2f26,70,81,118,25,166,86,133,84,70,87);
     poly(0xf86239,70,81,118,25,133,80);
     poly(0xbe3923,118,25,166,86,133,80);
     poly(0xffcf78,72,79,133,77,166,83,166,88,133,83,72,86);
     poly(0xff9950,69,80,118,25,115,35,80,80);
     // Foreground tree canopy
     circle(0x164c40,255,2,175,38);circle(0x205746,255,36,192,28);
     circle(0x143f36,255,257,165,34);circle(0x246252,255,204,203,29);
     circle(0x124338,255,169,204,22);circle(0x256751,255,70,208,24);
     if(mid){
       circle(0x417b54,255,14,175,18);circle(0x225744,255,239,159,22);
       circle(0x174536,255,39,202,23);circle(0x123833,255,230,200,34);
     }
     poly(0x0a3530,-1,180,49,203,105,200,180,198,262,173,262,262,-1,262);
     // Gently curving golden walk toward the little tower
     using(var p=new GraphicsPath()){
       p.AddBezier(104,201,204,211,72,218,69,258);
       p.AddLine(69,258,114,258);p.AddBezier(114,258,108,223,197,209,113,201);
       p.CloseFigure();using(var b=new SolidBrush(C(0xf6cb78)))g.FillPath(b,p);
     }
     g.ResetClip();
     if(mid)using(var border=round(4.6f,53.4f))using(var pen=new Pen(Color.FromArgb(115,C(0xffdf9d)),2.2f))g.DrawPath(pen,border);
     using(var h=Graphics.FromImage(small)){
       h.InterpolationMode=InterpolationMode.HighQualityBicubic;h.PixelOffsetMode=PixelOffsetMode.HighQuality;
       h.DrawImage(large,new Rectangle(0,0,n,n),0,0,n*aa,n*aa,GraphicsUnit.Pixel);
     }
    }
    return small;
  }
  static byte[] Dib(Bitmap b){
    int n=b.Width,stride=((n+31)/32)*4;
    using(var s=new MemoryStream())using(var w=new BinaryWriter(s)){
      w.Write(40);w.Write(n);w.Write(2*n);w.Write((ushort)1);w.Write((ushort)32);w.Write(0);
      w.Write(n*n*4);w.Write(0);w.Write(0);w.Write(0);w.Write(0);
      var mask=new byte[n*stride];
      for(int y=n-1;y>=0;--y)for(int x=0;x<n;++x){
        var pixel=b.GetPixel(x,y);w.Write(pixel.ToArgb());
        if(pixel.A==0)mask[(n-1-y)*stride+x/8]|=(byte)(128>>(x%8));
      }
      w.Write(mask);return s.ToArray();
    }
  }
  public static void Create(string root){
    int[] sizes={16,24,32,48,64,128,256};var data=new byte[sizes.Length][];
    var artist=new TowerArt();
    using(var strip=new Bitmap(656,280))
    using(var c=Graphics.FromImage(strip)){
      c.Clear(C(0xf2eee2));
      int offset=648;
      for(int i=sizes.Length-1;i>=0;i--){
        int n=sizes[i];offset-=n;
        using(var b=artist.render(n)){
          if(n==256)b.Save(Path.Combine(root,"preview.png"),ImageFormat.Png);
          if(n==256)data[i]=File.ReadAllBytes(Path.Combine(root,"preview.png"));
          else data[i]=Dib(b);
          c.DrawImageUnscaled(b,offset,140-n/2);
        }
        offset-=12;
      }
      strip.Save(Path.Combine(root,"sizes.png"),ImageFormat.Png);
    }
    using(var f=File.Create(Path.Combine(root,"app.ico")))using(var w=new BinaryWriter(f)){
      w.Write((ushort)0);w.Write((ushort)1);w.Write((ushort)sizes.Length);
      int start=6+16*sizes.Length;
      for(int i=0;i<sizes.Length;i++){
        int n=sizes[i];w.Write((byte)n);w.Write((byte)n);w.Write((ushort)0);
        w.Write((ushort)1);w.Write((ushort)32);w.Write(data[i].Length);w.Write(start);start+=data[i].Length;
      }
      foreach(var blob in data)w.Write(blob);
    }
    foreach(int size in new int[]{16,24,32,48,64,128})using(var ico=new Icon(Path.Combine(root,"app.ico"),size,size)){
      if(ico.Width!=size||ico.Height!=size)throw new IOException("Resource size mismatch");
    }
  }
}
'@
[TowerArt]::Create($PSScriptRoot)
