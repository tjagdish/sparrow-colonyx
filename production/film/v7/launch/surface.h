struct Mips{
    vector<vector<float>>levels;
    int w;
    Mips(string path){
        Frame src(path);w=src.w;int n=w;
        levels.emplace_back(w*w);
        for(int i=0;i<w*w;i++){auto c=src.px[i];levels[0][i]=(.25f*c.r+.65f*c.g+.1f*c.b)/255;}
        while(n>2){
            int m=n/2;vector<float> dst(m*m);auto&b=levels.back();
            for(int y=0;y<m;y++)for(int x=0;x<m;x++){
               int s=y*2*n+x*2;dst[y*m+x]=.25f*(b[s]+b[s+1]+b[s+n]+b[s+n+1]);
            }
            n=m;levels.push_back(std::move(dst));
        }
    }
    float tex(float u,float v,int k)const{
        int n=w>>k;
        float x=frac(u)*(n-1),y=frac(v)*(n-1);
        int idx=min(int(x),n-2)+n*min(int(y),n-2);auto&b=levels[k];
        return ler(ler(b[idx],b[idx+1],frac(x)),ler(b[idx+n],b[idx+n+1],frac(x)),frac(y));
    }
    float sample(float u,float v,float pix)const{
        float lod=clamp(log2f(max(.001f,pix*w)),.0f,levels.size()-1.001f);
        return ler(tex(u,v,int(lod)),tex(u,v,int(lod)+1),frac(lod));
    }
};
Mips greeble("site/body_col.png"),scuffed("out/v7/launch/plate.png"),asphalt("out/v7/launch/floor.png");
