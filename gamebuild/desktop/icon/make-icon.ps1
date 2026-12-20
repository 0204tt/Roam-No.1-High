$ErrorActionPreference='Stop'
[void][System.Drawing.Bitmap].Assembly
[void][System.Drawing.PointF].Assembly
$refs=[System.AppDomain]::CurrentDomain.GetAssemblies()|Where-Object { $_.FullName -match 'System.Drawing|System.Private.Windows' } | ForEach-Object {$_.Location}
$refs+=Join-Path $PSHOME "System.Numerics.Vectors.dll"
Add-Type -ReferencedAssemblies $refs -TypeDefinition @'
using System;
using System.IO;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.Drawing.Imaging;
public sealed class SchoolBadge : IDisposable {
  readonly Bitmap source;
  public SchoolBadge(string dir) {
    source = new Bitmap(Path.Combine(dir,"crest-source.png"));
    if(source.Width!=1206 || source.Height!=1188)throw new InvalidDataException("Check school badge source size");
  }
  public void Dispose(){ source.Dispose(); }
  Bitmap render(int n){
    // Project the supplied crest into each Win32 icon slot. Preserve the white
    // field and lettering. Only the Windows mask outside the roundel is clear.
    var b=new Bitmap(n,n,PixelFormat.Format32bppArgb);
    using(var g=Graphics.FromImage(b))
    using(var wrap=new ImageAttributes()){
      wrap.SetWrapMode(WrapMode.TileFlipXY);
      g.CompositingMode=CompositingMode.SourceCopy;
      g.InterpolationMode=InterpolationMode.HighQualityBicubic;
      g.PixelOffsetMode=PixelOffsetMode.Half;
      g.DrawImage(source,new Rectangle(0,0,n,n),1,-6,1204,1204,GraphicsUnit.Pixel,wrap);
    }
    for(int y=0;y<n;++y)for(int x=0;x<n;++x){
      double dx=x+.5-n*.5,dy=y+.5-n*.5;
      double coverage=(n*.5+.5)-Math.Sqrt(dx*dx+dy*dy);
      if(coverage>=1)continue;
      Color p=b.GetPixel(x,y); b.SetPixel(x,y,coverage<=0?Color.Transparent:Color.FromArgb((int)(coverage*255+.5),p.R,p.G,p.B));
    }
    return b;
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
    int[] sizes={16,20,24,32,40,48,64,96,128,256};var data=new byte[sizes.Length][];
    using(var artist=new SchoolBadge(root))
    using(var strip=new Bitmap(860,280))
    using(var c=Graphics.FromImage(strip)){
      c.Clear(Color.FromArgb(31,51,50));
      int offset=852;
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
    foreach(int size in new int[]{16,20,24,32,40,48,64,96,128})using(var ico=new Icon(Path.Combine(root,"app.ico"),size,size)){
      if(ico.Width!=size||ico.Height!=size)throw new IOException("Resource size mismatch");
    }
  }
}
'@
[SchoolBadge]::Create($PSScriptRoot)
