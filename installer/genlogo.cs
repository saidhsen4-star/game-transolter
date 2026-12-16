using System;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.Drawing.Imaging;
using System.Drawing.Text;
using System.Runtime.InteropServices;

class GenLogo
{
    static string T = @"C:\Users\parja\AppData\Local\Temp\opencode";

    static void Main()
    {
        int W = 2048, H = 909;
        PrivateFontCollection pfc = new PrivateFontCollection();
        pfc.AddFontFile(@"C:\Windows\Fonts\Rabar_C.ttf");
        FontFamily fam = pfc.Families[0];

        Bitmap canvas = new Bitmap(W, H, PixelFormat.Format32bppArgb);
        using (Graphics g = Graphics.FromImage(canvas))
        {
            g.Clear(Color.Black);
            g.SmoothingMode = SmoothingMode.AntiAlias;
            g.TextRenderingHint = TextRenderingHint.AntiAliasGridFit;

            StringFormat sf = new StringFormat(StringFormat.GenericTypographic);
            sf.Alignment = StringAlignment.Center;
            sf.LineAlignment = StringAlignment.Center;
            sf.FormatFlags |= StringFormatFlags.DirectionRightToLeft;
            sf.FormatFlags |= StringFormatFlags.NoWrap;

            StringFormat sfLtr = new StringFormat(StringFormat.GenericTypographic);
            sfLtr.Alignment = StringAlignment.Center;
            sfLtr.LineAlignment = StringAlignment.Center;
            sfLtr.FormatFlags |= StringFormatFlags.NoWrap;

            using (Font title = new Font(fam, 200, FontStyle.Bold, GraphicsUnit.Pixel))
            using (SolidBrush br = new SolidBrush(Color.White))
                g.DrawString("فانتۆم بلەید زێرۆ", title, br, new RectangleF(0, 170, W, 380), sf);

            using (Pen pen = new Pen(Color.White, 2f))
                g.DrawLine(pen, W / 2 - 250, 592, W / 2 + 250, 592);

            using (Font sub = new Font(fam, 52, FontStyle.Regular, GraphicsUnit.Pixel))
            using (SolidBrush br = new SolidBrush(Color.White))
                g.DrawString("کوردی (سۆرانی)", sub, br, new RectangleF(0, 615, W, 110), sf);

            using (Font en = new Font("Georgia", 32, FontStyle.Regular, GraphicsUnit.Pixel))
            using (SolidBrush br = new SolidBrush(Color.White))
                g.DrawString("P H A N T O M   B L A D E   Z E R O", en, br, new RectangleF(0, 735, W, 80), sfLtr);
        }

        BitmapData sd = canvas.LockBits(new Rectangle(0, 0, W, H), ImageLockMode.ReadOnly, PixelFormat.Format32bppArgb);
        Bitmap outb = new Bitmap(W, H, PixelFormat.Format32bppArgb);
        BitmapData dd = outb.LockBits(new Rectangle(0, 0, W, H), ImageLockMode.WriteOnly, PixelFormat.Format32bppArgb);
        int n = sd.Stride * H;
        byte[] sb = new byte[n];
        byte[] db = new byte[n];
        Marshal.Copy(sd.Scan0, sb, 0, n);
        int maxA = 0;
        for (int i = 0; i < n; i += 4)
        {
            byte b = sb[i], gg = sb[i + 1], r = sb[i + 2];
            byte a = b; if (gg > a) a = gg; if (r > a) a = r;
            if (a > maxA) maxA = a;
            db[i] = 255; db[i + 1] = 255; db[i + 2] = 255; db[i + 3] = a;
        }
        Marshal.Copy(db, 0, dd.Scan0, n);
        canvas.UnlockBits(sd);
        outb.UnlockBits(dd);

        string outp = System.IO.Path.Combine(T, "kurdish_logo.png");
        outb.Save(outp, ImageFormat.Png);
        Console.WriteLine("saved " + outp + " maxAlpha=" + maxA);
        canvas.Dispose();
        outb.Dispose();
    }
}
