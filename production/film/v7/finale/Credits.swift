import AppKit
import CoreText
// Native grayscale glyph masks at 3x resolution, on the same baseline as the v6 title.
let output = URL(fileURLWithPath:"out/v7/finale")
for (caption,pt,spacing,filename) in [("A COLONYX SERIES",60.0,0.405,"series"),("DAN ENGLISH",92.0,0.32,"name")] {
    let s=3, w=3840*s, h=400*s
    let ctx=CGContext(data:nil,width:w,height:h,bitsPerComponent:8,bytesPerRow:w,space:CGColorSpaceCreateDeviceGray(),bitmapInfo:CGImageAlphaInfo.none.rawValue)!
    let attributes:[NSAttributedString.Key:Any] = [.font:NSFont(name:"AvenirNext-Medium",size:pt*Double(s))!,.foregroundColor:NSColor.white,.kern:pt*Double(s)*spacing]
    let line=CTLineCreateWithAttributedString(NSAttributedString(string:caption,attributes:attributes))
    let bounds=CTLineGetImageBounds(line,ctx)
    ctx.textPosition=CGPoint(x:Double(w)*0.5-bounds.midX,y:Double(s)*150.0)
    ctx.setShouldAntialias(true)
    ctx.setShouldSmoothFonts(false)
    CTLineDraw(line,ctx)
    let small=CGContext(data:nil,width:3840,height:400,bitsPerComponent:8,bytesPerRow:3840,space:CGColorSpaceCreateDeviceGray(),bitmapInfo:CGImageAlphaInfo.none.rawValue)!
    small.interpolationQuality = .high
    small.draw(ctx.makeImage()!,in:CGRect(x:0,y:0,width:3840,height:400))
    var data=Data(bytes:small.data!,count:3840*400)
    data.append(Data(count:3840*400))
    try data.write(to:output.appendingPathComponent(filename+".dat"))
    print(caption, bounds.width/CGFloat(s))
}
