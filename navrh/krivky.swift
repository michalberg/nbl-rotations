// písmena názvu jako křivky: swift navrh/krivky.swift > navrh/nazvy.json
import CoreText
import Foundation
let F=[("uzke","AvenirNextCondensed-HeavyItalic"),("siroke","AvenirNext-HeavyItalic"),("rovne","AvenirNextCondensed-Heavy"),("din","DINCondensed-Bold"),("patky","Rockwell-Bold")]
var V:[String:Any]=[:]
for (k,n) in F{
 let f=CTFontCreateWithName(n as CFString,100,nil)
 var o:[String:Any]=["font":CTFontCopyPostScriptName(f) as String]
 for t in ["NBL data","ŽBL data"]{
  let l=CTLineCreateWithAttributedString(NSAttributedString(string:t,attributes:[NSAttributedString.Key(kCTFontAttributeName as String):f]))
  var d=["",""];var b=CGRect.null
  for r in CTLineGetGlyphRuns(l) as! [CTRun]{
   let c=CTRunGetGlyphCount(r);var g=[CGGlyph](repeating:0,count:c),p=[CGPoint](repeating:.zero,count:c),x=[CFIndex](repeating:0,count:c)
   CTRunGetGlyphs(r,CFRange(),&g);CTRunGetPositions(r,CFRange(),&p);CTRunGetStringIndices(r,CFRange(),&x)
   let rf=(CTRunGetAttributes(r) as NSDictionary)[kCTFontAttributeName as String] as! CTFont
   for i in 0..<c{ guard let q=CTFontCreatePathForGlyph(rf,g[i],nil) else{continue}
    var m=CGAffineTransform(a:1,b:0,c:0,d:-1,tx:p[i].x,ty:0);let z=q.copy(using:&m)!;b=b.union(z.boundingBoxOfPath)
    var s="";func e(_ a:CGPoint)->String{String(format:"%.1f %.1f",a.x,a.y)}
    z.applyWithBlock{u in let a=u.pointee.points;switch u.pointee.type{case .moveToPoint:s+="M"+e(a[0]);case .addLineToPoint:s+="L"+e(a[0]);case .addQuadCurveToPoint:s+="Q"+e(a[0])+" "+e(a[1]);case .addCurveToPoint:s+="C"+e(a[0])+" "+e(a[1])+" "+e(a[2]);case .closeSubpath:s+="Z";@unknown default:break}}
    d[x[i]<3 ? 0:1]+=s}
  }
  o[String(t.prefix(3))]=["d":d,"box":[b.minX,b.minY,b.width,b.height].map{(Double($0)*10).rounded()/10}]
 }
 V[k]=o}
print(String(data:try! JSONSerialization.data(withJSONObject:V,options:[.sortedKeys]),encoding:.utf8)!)
