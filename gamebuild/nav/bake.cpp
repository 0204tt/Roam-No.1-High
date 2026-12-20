// Native offline collision rasterizer. World coordinates: meter scale, north = +y, up = +z.
#include <cstdio>
#include <algorithm>
#include <vector>
#include <cmath>
#include <cstdint>
using namespace std;
const int S=8, W=448*S, H=520*S, X=226*S,Y=126*S, N=W*H;
float zbuf[N]; uint8_t block[N], valid[N], marked[N], field[N];
struct Pt {float x,y,z;};
struct Tri {Pt p[3];float type;};
int at(float x,float y) {return int(x*S+X)+int(y*S+Y)*W;}
const float eps=.002f;
void raster(Tri &tri){
  int type=int(tri.type);
  Pt v[3];
  float z=-1e4f,lo=1e4f;
  float miny=1e6f,maxy=-1e6f,minx=1e6f,maxx=-1e6f;
  for(int i=0;i<3;i++){
    v[i]=tri.p[i]; auto &a=v[i];
    a.x=a.x*S+X;a.y=a.y*S+Y;
    z=max(z,a.z);lo=min(lo,a.z);
    miny=min(miny,a.y);maxy=max(maxy,a.y);
    minx=min(minx,a.x);maxx=max(maxx,a.x);
  }
  if(miny>=H||maxy<=0||minx>=W||maxx<=0||lo>2.1)return;
  if(type==4)return;
  float dz=z-lo;
  bool flat=dz<.005f;
  bool land=(flat&&lo>=.016&&z<.391&&type==0)||(type==7&&flat);
  bool arch=(type==1), deck=(type==2&&flat&&lo>=-2.24f&&z<.175f);
  bool hard=(type==0&&z>.394)||(type==3)||(type==5)||(type==2&&(z>.333||(lo<-0.9&&dz>.40)));
  if(type==2&&flat&&z<.18&&z>-.01&&lo<0 &&maxx-minx<1.5f &&maxy-miny<1.5f)deck=false;
  if(!arch&&!land&&!deck&&!hard)return;
  float inv=0,gx=0,gy=0;
  if(arch){
    auto &a=v[0],&b=v[1],&c=v[2];
    float ux=b.x-a.x,uy=b.y-a.y,vx=c.x-a.x,vy=c.y-a.y;
    float det=ux*vy-uy*vx;
    if(fabsf(det)<1e-6)return;
    gx=((b.z-a.z)*vy-(c.z-a.z)*uy)/det;
    gy=(ux*(c.z-a.z)-vx*(b.z-a.z))/det;
  }
  // Conservative scanline coverage also catches vertical triangles (rims, fence wire and paper-thin panes).
  for(int y=max(0,int(floorf(miny)));y<=min(H-1,int(floorf(maxy)));y++){
    float x0=1e6f,x1=-1e6f;
    for(int i=0;i<3;i++){
      const Pt &a=v[i],&b=v[(i+1)%3];
      if(a.y>=y&&a.y<=y+1){x0=min(x0,a.x);x1=max(x1,a.x);}
      if(a.y==b.y)continue;
      for(int k=y;k<y+2;k++){
        if((a.y<k&&b.y<k)||(a.y>k&&b.y>k))continue;
        float x=a.x+(k-a.y)*(b.x-a.x)/(b.y-a.y);
        x0=min(x0,x);x1=max(x1,x);
      }
    }
    int a=max(0,int(floorf(x0))),b=min(W-1,int(floorf(x1)));
    if(hard)for(int i=a+y*W;i<=b+y*W;i++)block[i]=1;
    else for(int x=a;x<=b;x++){
      int i=x+y*W;
      float d=arch ? v[0].z+gx*(x+.5f-v[0].x)+gy*(y+.5f-v[0].y) : z;
      zbuf[i]=max(d,zbuf[i]);
    }
  }
}
int main(){
  fill(zbuf,zbuf+N,-100.f);
  FILE *fp=fopen("tr.bin","rb"); if(!fp)return 2;
  Tri t;while(fread(&t,sizeof t,1,fp))raster(t);
  fclose(fp);
  fp=fopen("trees.bin","rb");
  Pt trunk;
  while(fread(&trunk,sizeof trunk,1,fp)){
    float x=trunk.x*S+X-.5f,y=trunk.y*S+Y-.5f,r=trunk.z*S+.28;
    for(int v=max(0,int(y-r));v<=min(H-1,int(y+r));v++)
    for(int u=max(0,int(x-r));u<=min(W-1,int(x+r));u++)if(powf(v-y,2)+powf(u-x,2)<=r*r)block[u+W*v]=1;
  }
  fclose(fp);
  for(int j=0;j<H;j++)for(int k=0;k<W;k++){
    int i=k+W*j;
    float x=(k+.5f-X)/S,y=(j+.5f-Y)/S;
    // The forecourt ends at the near kerb; stay out of the traffic lanes.
    if(x<-224.14f||x>217.16f||y>386.45f||y<-122.46f||(y<-92.24f&&fabsf(x)>35.f)){block[i]=1;continue;}
    if(fabsf(x)<9.88f&&y>-81.f&&y<-44.20f)block[i]=1;
    if(x*x/(22.9f*22.9f)+y*y/(13.45f*13.45f)<1.f)block[i]=1;
    // Only actual ground supports walking, never the surface of water.
    if(zbuf[i]<-2.25f)block[i]=1;
    // Cut vertical sides of raised platforms, leave steps <= 28 cm passable.
    if(i>W)for(int d:{1,W}){
      float gap=fabs(zbuf[i]-zbuf[i-d]);
      if(gap>.286f&&gap<40.f&&(min(zbuf[i],zbuf[i-d])<-.05f||max(zbuf[i],zbuf[i-d])>.39f)){
        // Mark the upper lip. For the north deck the lower face is already
        // offset one 12.5cm cell by rasterization and receives capsule padding.
        if(x>=164.f&&x<=167.f&&y>=62.f&&y<=69.f)block[(zbuf[i]>zbuf[i-d])?i:i-d]=1;
        else block[i]=block[i-d]=1;
      }
    }
  }
  fp=fopen("alt.bin","wb");fwrite(zbuf,sizeof(float),N,fp);fclose(fp);
  fp=fopen("hard.bin","wb");fwrite(block,1,N,fp);fclose(fp);
  // Inflate by player radius, approximately 30 cm; connected flood fill excludes building interiors.
  vector<int> offsets;
  for(int a=-3;a<=3;a++)for(int b=-3;b<=3;b++)if(a*a+b*b<=6)offsets.push_back(a+W*b);
  for(int i=W*3;i<N-W*3;i++){
    valid[i]=1;
    const bool narrow=(i%W >= X+164*S && i%W < X+167*S && i/W>Y+62*S && i/W<Y+69*S && zbuf[i]<.1f);
    // Tight north stair: the ground edge and handrail are already rasterized
    // conservatively on both sides; avoid double-counting 1 cell of clearance.
    if(narrow){
      for(int u=-1;u<=1;u++)for(int v=-1;v<=1;v++)if(block[i+u+v*W])valid[i]=0;
    }else for(int d:offsets)if(block[i+d]){valid[i]=0;break;}
  }
  for(int i=0;i<N;i++)field[i]=valid[i]?unsigned(roundf(zbuf[i]*50.f)+126):0;
  fp=fopen("raw.bin","wb");fwrite(field,1,N,fp);fclose(fp);
  vector<int> q;q.reserve(N);
  int start=at(12.8f,-115.5f);
  if(!valid[start]){puts("spawn collides");return 3;}
  q.push_back(start);marked[start]=1;
  for(size_t p=0;p<q.size();p++){
    int i=q[p];
    for(int d:{1,-1,W,-W}){
      if(!marked[i+d]&&valid[i+d]){marked[i+d]=1;q.push_back(i+d);}
    }
  }
  printf("walkable: %.0f m2, connected %.2f%%\n",q.size()/float(S*S),100.f*q.size()/count(valid,valid+N,1));
  for(float x:{-12.8f,12.8f})for(float y=-115.5f;y<=-90.8f;y+=.0625f){
    if(!marked[at(x,y)]){printf("South gate obstruction at %.3f, %.3f\n",x,y);return 4;}
  }
  for(int i=0;i<N;i++)if(!marked[i])field[i]=0;
  fp=fopen("grid.bin","wb");fwrite(field,1,N,fp);fclose(fp);
}
