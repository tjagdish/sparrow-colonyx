// Text-only slates for the private side-by-side review. AppKit runs offscreen.
#import <AppKit/AppKit.h>
int main(){
  @autoreleasepool {
    NSArray *left=@[@"NEW MEXICO     /     0:16",@"CONVOY AND TRAIN     /     0:36.5",@"THE NAMES     /     0:48"];
    NSArray *right=@[left[0],left[1],@"THE NAMES     /     1:28"];
    for(int i=0;i<3;i++){
      NSBitmapImageRep *im=[[NSBitmapImageRep alloc] initWithBitmapDataPlanes:nil pixelsWide:3072 pixelsHigh:104 bitsPerSample:8 samplesPerPixel:4 hasAlpha:YES isPlanar:NO colorSpaceName:NSCalibratedRGBColorSpace bytesPerRow:0 bitsPerPixel:0];
      [NSGraphicsContext saveGraphicsState];
      [NSGraphicsContext setCurrentContext:[NSGraphicsContext graphicsContextWithBitmapImageRep:im]];
      [[NSColor blackColor] setFill]; NSRectFill(NSMakeRect(0,0,3072,104));
      for(int j=0;j<2;j++){
        NSString *name=j?@"V5":@"V4";
        NSString *label=j?right[i]:left[i];
        NSDictionary *top=@{NSFontAttributeName:[NSFont fontWithName:@"AvenirNext-DemiBold" size:38],NSKernAttributeName:@3, NSForegroundColorAttributeName:[NSColor whiteColor]};
        NSDictionary *caption=@{NSFontAttributeName:[NSFont fontWithName:@"AvenirNext-Medium" size:27],NSKernAttributeName:@4, NSForegroundColorAttributeName:[NSColor colorWithWhite:.82 alpha:1]};
        [name drawAtPoint:NSMakePoint(42+j*1536,25) withAttributes:top];
        [label drawAtPoint:NSMakePoint(143+j*1536,31) withAttributes:caption];
      }
      [NSGraphicsContext restoreGraphicsState];
      NSData *png=[im representationUsingType:NSBitmapImageFileTypePNG properties:@{}];
      if(![png writeToFile:[NSString stringWithFormat:@"out/v5/qc/slate%d.png",i] atomically:YES])return 1;
    }
  }
  return 0;
}
