// Shade the docking collars, pressure seams and small ports on the three
// docked transports, using the actual mesh intersection in the ship's frame.
V docking(V p,V c,V ray,float footprint){
    if(p.x<163||p.x>206.05f)return c;
    for(float a : {.9f,2.99f,5.08f}){
        V up={0,cosf(a),sinf(a)},across=cross(X,up);
        V pos=p-up*25;
        float x=p.x,v=dot(pos,up),u=dot(pos,across),r=hypotf(v,u);
        if(r>6.3f||r<.15f)continue;
        float th=atan2f(u,v);
        V normal=norm(up*v+across*u+X*(x>204?2*r:x>196?.25f*r:x<170&&x>168?-.6f*r:0.f));
        float grazing=sat(-dot(normal,norm(ray)));
        float F=clamp(footprint/(.52f+.61f*grazing),.13f,.55f);
        auto stroke=[&](float d,float width){
            return ss(width+F,width-F,abs(d))*min(1.f,width/F*1.4f);
        };
        float seam=max(stroke(x-195.7f,.21f),max(stroke(x-171.45f,.17f),stroke(x-182.75f,.12f)));
        float side=ss(169,171,x)*ss(196,195,x);
        float spar=stroke(remainderf(th,pi/8)*r,.105f)*side;
        float collar=ss(169.8f,168.9f,x);
        c=c*(1.f-.37f*seam-.27f*spar-.52f*collar);
        c=c+V{.037f,.044f,.06f}*((stroke(x-196.15f,.11f)+stroke(x-171.9f,.12f))*.82f);
        float port=stroke(remainderf(th,pi/6.f)*r,.39f);
        float window=port*stroke(x-199.5f,.4f);
        float dark=stroke(x-199.5f,.86f);
        float tile=sinf(17.f*floorf(x/3.1f)+4.7f*floorf(th*15.f/pi));
        c=c*(1.f+tile*.045f-.58f*dark)+V{.64,.57,.43}*(window*.74f);
        float path=stroke(remainderf(th,pi*.5f)*r,.52f)*ss(174,175,x)*ss(192,191,x);
        c=ler(c,c*V{.37f,.54f,.7f},path*.67f);
        // Earth is one broad, cool reflector on the belly.
        V bounced=norm(ray)-normal*(2.f*dot(normal,norm(ray)));
        c=c+V{.067,.10,.16}*(ss(-.04f,-.62f,bounced.z)*(.44f+.56f*sq(1-grazing))*(1-.76f*seam));
        return c;
    }
    return c;
}
