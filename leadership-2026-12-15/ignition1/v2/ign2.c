/* IGNITION-1 engine (original work). A search program is a 260-bit string for a tiny VM that
 * searches bitstrings. Because programs ARE bitstrings, any program can drive the search for
 * its own successor: level-0 problem = combinatorial instance, level-1 problem = "find a better
 * search program". No model calls, no files read, deterministic given seeds. gcc -O2 -lm */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <math.h>
typedef uint64_t u64; typedef uint8_t u8;
#define L 20
#define IB 13
#define GN (L*IB)
#define MAXN 264
#ifndef SA_T0
#define SA_T0 22 /* T=0.10, best of grid on dev families at E=400 */
#endif
typedef struct{u64 s;} Rng;
static inline u64 rn(Rng*r){u64 z=(r->s+=0x9E3779B97F4A7C15ULL);z=(z^(z>>30))*0xBF58476D1CE4E5B9ULL;z=(z^(z>>27))*0x94D049BB133111EBULL;return z^(z>>31);}
static inline double ru(Rng*r){return ((rn(r)>>11)+0.5)*(1.0/9007199254740992.0);}
static inline int ri(Rng*r,int n){return (int)(rn(r)%(u64)n);}
static u64 mix(u64 a,u64 b){Rng r={a*0x2545F4914F6CDD1DULL^(b+0x9E3779B97F4A7C15ULL)};rn(&r);return rn(&r);}
static u64 C_inner=0,C_instr=0,C_outer=0,L_cost,L_inner,L_instr,L_outer;           /* full compute ledger */
/* ---------- level-0 families ---------- */
enum{F_SAT,F_NK,F_CUT,F_QUBO,F_LABS,F_XOR,F_TRAP,F_VC,F_SPIN,NF};
static const char*FN[NF]={"maxsat3","nk","maxcut","qubo","labs","xorsat3","trap5","vertexcover","spinglass2d"};
typedef struct{int fam,n,m; int a[1400],b[1400],c[1400]; double w[4200]; double mu,ref; u64 id;} Inst;
static void mk(Inst*I,int fam,u64 seed){ Rng r={mix(seed,1000+fam)}; I->fam=fam; I->id=mix(seed,fam); int i,j,k,n;
 switch(fam){
 case F_SAT: n=I->n=80; I->m=344; for(i=0;i<I->m;i++){I->a[i]=ri(&r,n)*2+ri(&r,2);I->b[i]=ri(&r,n)*2+ri(&r,2);I->c[i]=ri(&r,n)*2+ri(&r,2);} break;
 case F_NK: n=I->n=64; for(i=0;i<n;i++)for(j=0;j<5;j++)I->a[i*5+j]=ri(&r,n); for(i=0;i<n*64;i++)I->w[i]=ru(&r); break;
 case F_CUT: n=I->n=80; I->m=320; for(i=0;i<I->m;i++){I->a[i]=ri(&r,n);I->b[i]=ri(&r,n);I->w[i]=ru(&r);} break;
 case F_QUBO: n=I->n=56; for(i=0;i<n*n;i++)I->w[i]=ru(&r)*2-1; break;
 case F_LABS: n=I->n=40+2*ri(&r,12); break;
 case F_XOR: n=I->n=60; I->m=150; for(i=0;i<I->m;i++){I->a[i]=ri(&r,n);I->b[i]=ri(&r,n);I->c[i]=ri(&r,n);I->w[i]=ri(&r,2);} break;
 case F_TRAP: n=I->n=75; for(i=0;i<n;i++){I->a[i]=i;I->b[i]=ri(&r,2);} for(i=n-1;i>0;i--){j=ri(&r,i+1);k=I->a[i];I->a[i]=I->a[j];I->a[j]=k;} break;
 case F_VC: n=I->n=80; I->m=200; for(i=0;i<I->m;i++){I->a[i]=ri(&r,n);do I->b[i]=ri(&r,n);while(I->b[i]==I->a[i]);} break;
 case F_SPIN: n=I->n=81; for(i=0;i<2*n;i++)I->w[i]=ri(&r,2)*2-1; break; } }
static double ev(const Inst*I,const u8*x){ int i,j,n=I->n; double s=0; C_inner++;
 switch(I->fam){
 case F_SAT: {int t=0; for(i=0;i<I->m;i++) t+= (x[I->a[i]>>1]^(I->a[i]&1))|(x[I->b[i]>>1]^(I->b[i]&1))|(x[I->c[i]>>1]^(I->c[i]&1)); return t;}
 case F_NK: for(i=0;i<n;i++){int k=x[i];const int*q=I->a+i*5;k=k<<1|x[q[0]];k=k<<1|x[q[1]];k=k<<1|x[q[2]];k=k<<1|x[q[3]];k=k<<1|x[q[4]];s+=I->w[i*64+k];} return s;
 case F_CUT: for(i=0;i<I->m;i++) s+=I->w[i]*(x[I->a[i]]^x[I->b[i]]); return s;
 case F_QUBO: {double xd[64]; for(i=0;i<n;i++)xd[i]=x[i]; for(i=0;i<n;i++) if(x[i]){const double*w=I->w+i*n; for(j=0;j<n;j++) s+=w[j]*xd[j];}} return s;
 case F_LABS:{ long e=0; for(int k=1;k<n;k++){int c=0;for(i=0;i+k<n;i++)c+=x[i]^x[i+k];c=n-k-2*c;e+=(long)c*c;} return (double)n*n/(2.0*e);}
 case F_XOR: {int t=0; for(i=0;i<I->m;i++) t+=(x[I->a[i]]^x[I->b[i]]^x[I->c[i]])==(int)I->w[i]; return t;}
 case F_TRAP:{ for(i=0;i<n;i+=5){int u=0;for(j=0;j<5;j++)u+=x[I->a[i+j]]^I->b[I->a[i+j]]; s+= u==5?5:4-u;} return s;}
 case F_VC:{ int un=0,c=0;for(i=0;i<I->m;i++)un+=!(x[I->a[i]]|x[I->b[i]]);for(i=0;i<n;i++)c+=x[i];return -(c+2.0*un);}
 case F_SPIN: for(i=0;i<n;i++){int rr=i/9,cc=i%9,q=2*x[i]-1; s+=q*((2*x[rr*9+(cc+1)%9]-1)*I->w[i]+(2*x[((rr+1)%9)*9+cc]-1)*I->w[81+i]);} return s; }
 return 0;}
/* ---------- problem abstraction ---------- */
typedef double (*EvF)(void*,const u8*);
typedef struct{int n; EvF f; void*ctx; const u8*start; u64 cap;} Prob;
/* compute unit: 1 objective evaluation, or 30 VM instructions. cap=0 means no ledger cap (inner level). */
#define COST() (C_inner+C_instr/30)
static double evI(void*c,const u8*x){return ev((Inst*)c,x);}
/* ---------- VM ---------- */
typedef struct{u8 op,a,b,c;} Ins;
static void dec(const u8*g,Ins*p){for(int i=0;i<L;i++){int v=0;for(int j=0;j<IB;j++)v=v<<1|g[i*IB+j];p[i]=(Ins){v>>9,(v>>6)&7,(v>>3)&7,v&7};}}
static void enc(const Ins*p,u8*g){for(int i=0;i<L;i++){int v=p[i].op<<9|p[i].a<<6|p[i].b<<3|p[i].c;for(int j=0;j<IB;j++)g[i*IB+j]=(v>>(IB-1-j))&1;}}
static const double CT[8]={0,0.001,0.01,0.05,0.2,0.5,1,2}, CM[8]={1,-1,2,3,5,0.5,10,20};
static inline double cl(double v){return v!=v?0:(v>1e9?1e9:(v<-1e9?-1e9:v));}
static double run(const u8*g,Prob*P,int B,u64 seed,u8*bestx){
 static u8 SB[3][4][MAXN]; static int depth=0; u8(*S)[MAXN]=SB[depth]; depth++;
 Ins p[L]; dec(g,p); Rng r={mix(seed,77)}; int n=P->n,i,e=0; double F[4],R[8]={0},best,mu=0,sd=0,fs[8]; u8 t[MAXN];
 /* 8 charged initialisation evaluations give scale information to every program identically */
 for(i=0;i<n;i++)S[0][i]=P->start?P->start[i]:(rn(&r)>>63); fs[0]=P->f(P->ctx,S[0]); best=fs[0]; memcpy(bestx,S[0],n);
 for(int k=1;k<8;k++){for(i=0;i<n;i++)t[i]=rn(&r)>>63; fs[k]=P->f(P->ctx,t); if(fs[k]>best){best=fs[k];memcpy(bestx,t,n);}}
 e=8; for(int k=0;k<8;k++)mu+=fs[k]/8; for(int k=0;k<8;k++)sd+=(fs[k]-mu)*(fs[k]-mu)/7; sd=sqrt(sd); if(sd<1e-6)sd=1e-6;
 for(int k=1;k<4;k++)memcpy(S[k],S[0],n); for(int k=0;k<4;k++)F[k]=(fs[0]-mu)/sd;
 long ic=0,lim=30L*B; int pc=0;
 while(P->cap ? COST()+ic/30<P->cap : (e<B&&ic<lim)){ Ins q=p[pc]; ic++; pc++; int a=q.a&3,b=q.b&3; 
  switch(q.op){
  case 0: break;
  case 1: if(a!=b){memcpy(S[a],S[b],n);F[a]=F[b];} break;
  case 2: S[a][ri(&r,n)]^=1; F[a]=-1e9; break;
  case 3:{double v=fabs(R[q.b]);int k=v>n/2.0?n/2:(int)(v+0.5);if(k<1)k=1;while(k--)S[a][ri(&r,n)]^=1;F[a]=-1e9;break;}
  case 4: S[a][(int)fmod(fabs(R[q.b]),n)]^=1; F[a]=-1e9; break;
  case 5:{double v=P->f(P->ctx,S[a]);e++;if(v>best){best=v;memcpy(bestx,S[a],n);}F[a]=(v-mu)/sd;break;}
  case 6: for(i=0;i<n;i++)if(rn(&r)>>63)S[a][i]=S[b][i]; F[a]=-1e9; break;
  case 7: for(i=0;i<n;i++)S[a][i]=rn(&r)>>63; F[a]=-1e9; break;
  case 8: if(!(F[a]>=F[b]))pc+=q.c+1; break;
  case 9: if(!(R[q.a]<R[q.b]))pc+=q.c+1; break;
  case 10: R[q.a]=CT[q.b]*CM[q.c]; break;
  case 11: R[q.a]=cl(R[q.b]+R[q.c]); break;
  case 12: R[q.a]=cl(R[q.b]*R[q.c]); break;
  case 13: R[q.a]=(q.c&1)?log(fabs(R[q.b])+1e-12):exp(R[q.b]>20?20:R[q.b]); break;
  case 14: R[q.a]=cl(F[b]-F[q.c&3]); break;
  case 15: R[q.a]=(q.c&1)?1.0-(P->cap?fmin(1.0,(double)(COST()+ic/30)/P->cap):(double)e/B):ru(&r); break; }
  if(pc>=L)pc=0; }
 C_instr+=ic; depth--; return best; }
/* ---------- human-designed programs in the same language ---------- */
static void human(int which,int t0,int k,u8*g){ Ins p[L]; memset(p,0,sizeof p); int i=0;
 #define I_(o,x,y,z) p[i++]=(Ins){o,x,y,z}
 if(which==0){ /* RLS hill climber, accept >= : this is G0 */ I_(1,1,0,0);I_(2,1,0,0);I_(5,1,0,0);I_(8,1,0,0);I_(1,0,1,0); }
 if(which==1){ /* simulated annealing, linear cooling; k-flip */
  I_(1,1,0,0); if(k==1)I_(2,1,0,0); else {I_(10,7,6,k==2?2:3);I_(3,1,7,0);} I_(5,1,0,0);
  I_(15,1,0,0);I_(13,1,1,1);I_(15,2,0,1);I_(10,3,t0>>3,t0&7);I_(12,2,2,3);I_(12,1,1,2);I_(14,4,1,0);I_(9,1,4,0);I_(1,0,1,0); }
 if(which==3){ /* G0: deliberately weak hill climber, oversized mutation (k = table[t0][k]) */ I_(10,7,t0,k);I_(1,1,0,0);I_(3,1,7,0);I_(5,1,0,0);I_(8,1,0,0);I_(1,0,1,0); }
 if(which==2){ /* random restart sampler */ I_(7,1,0,0);I_(5,1,0,0); }
 enc(p,g); }
/* ---------- scoring ---------- */
#ifndef REFB
#define REFB 6000
#endif
static void prep(Inst*I){ static const int TT[4]={20,24+2,39,36}; Rng r={mix(I->id,5)}; u8 x[MAXN],bx[MAXN],g[GN]; double m=0; u64 s1=C_inner,s2=C_instr; for(int k=0;k<200;k++){for(int i=0;i<I->n;i++)x[i]=rn(&r)>>63;m+=ev(I,x)/200;} I->mu=m; I->ref=m+1e-9;
 for(int k=0;k<4;k++){ human(1,TT[k],1,g); Prob P={I->n,evI,I,0}; double v=run(g,&P,REFB,mix(I->id,6+k),bx); if(v>I->ref)I->ref=v; } C_inner=s1;C_instr=s2; } /* evaluator-side cost is not charged to any arm */
typedef struct{Inst*I;int n;int E;u64 seed;} Set;
static Set mkset(const int*f,int nf,int per,int E,u64 seed){Set s={malloc(sizeof(Inst)*nf*per),nf*per,E,seed};for(int i=0;i<nf*per;i++){mk(&s.I[i],f[i%nf],mix(seed,i/nf+1));prep(&s.I[i]);}return s;}
static double score(const u8*g,Set*s){double t=0;u8 bx[MAXN];for(int i=0;i<s->n;i++){Prob P={s->I[i].n,evI,&s->I[i],0};double v=run(g,&P,s->E,mix(s->seed,9000+i),bx);t+=(v-s->I[i].mu)/(s->I[i].ref-s->I[i].mu);}return t/s->n;}
static double evO(void*c,const u8*g){C_outer++;return score(g,(Set*)c);}
/* one improvement step: DRIVER searches program space from START. Best on dev; promoted only if it beats START on val. */
static int step(const u8*driver,const u8*start,Set*dev,Set*val,int B,u64 seed,u8*out,double*gain){
 C_inner=C_instr=C_outer=0; Prob P={GN,evO,dev,start,(u64)B*dev->n*dev->E*3/2}; u8 bx[MAXN]; run(driver,&P,20*B,seed,bx); L_cost=COST(); L_inner=C_inner; L_instr=C_instr; L_outer=C_outer; double a=score(bx,val),b=score(start,val); *gain=a-b; if(a>b){memcpy(out,bx,GN);return 1;} memcpy(out,start,GN); return 0; }
static void pr(const u8*g){for(int i=0;i<GN;i+=4){int v=0;for(int j=0;j<4;j++)v=v<<1|g[i+j];printf("%x",v);}}
static void knock(const u8*g,int i,u8*o){memcpy(o,g,GN);memset(o+i*IB,0,IB);}
#ifndef NO_MAIN
/* arms differ ONLY in which program drives the outer search; artifact inheritance is identical in all arms */
enum{A_IGNITE,A_FROZEN,A_HHC,A_HSA,A_PLACEBO,A_RS,A_NOINH,A_FG1,NA}; static const char*AN[NA]={"IGNITE","FROZEN_G0","HUMAN_HC","HUMAN_SA","PLACEBO_SHUFFLED","RANDOM_SEARCH","NO_INHERIT","FROZEN_GEN1"};
static void shuf(const u8*g,u64 sd,u8*o){Ins p[L];dec(g,p);Rng r={sd};for(int i=L-1;i>0;i--){int j=ri(&r,i+1);Ins t=p[i];p[i]=p[j];p[j]=t;}enc(p,o);}
/* edits = instruction slots where g differs from the lineage's GEN0 program */
static int edits(const u8*g,const u8*g0,int*at){int n=0;for(int i=0;i<L;i++)if(memcmp(g+i*IB,g0+i*IB,IB))at[n++]=i;return n;}
static void revert(const u8*g,const u8*g0,int slot,u8*o){memcpy(o,g,GN);memcpy(o+slot*IB,g0+slot*IB,IB);}
static void random_edit(const u8*g0,int n,u64 sd,u8*o){Rng r={sd};int p[L];for(int i=0;i<L;i++)p[i]=i;memcpy(o,g0,GN);for(int i=0;i<n;i++){int j=i+ri(&r,L-i),t=p[i];p[i]=p[j];p[j]=t;do{for(int b=0;b<IB;b++)o[p[i]*IB+b]=rn(&r)>>63;}while(!memcmp(o+p[i]*IB,g0+p[i]*IB,IB));}}
int main(int c,char**v){
 if(c<2)return 1; int DEV[3]={F_SAT,F_NK,F_CUT},PT[2]={F_QUBO,F_LABS},CF[4]={F_XOR,F_TRAP,F_VC,F_SPIN}; int E=getenv("E")?atoi(getenv("E")):400;
 u8 HC[GN],SA[GN],G0[GN]; human(0,0,0,HC); human(1,SA_T0,1,SA); human(3,6,7,G0); /* k=20 */ u8 RS[GN],W[GN]; human(2,0,0,RS); memcpy(W,G0,GN); /* W: weak common start of the ignition test */
 int strong=getenv("START")&&!strcmp(getenv("START"),"hc"); if(strong)memcpy(G0,HC,GN); /* fix 5: GEN0 = human hill climber */
 int SAT=getenv("SAT")?atoi(getenv("SAT")):SA_T0; human(1,SAT,1,SA);
 if(!strcmp(v[1],"selftest")){ /* evaluator sanity on every family: random search < hill climber, and encode/decode round trip. No evolved program is scored here. */
  int ok=1; for(int f=0;f<NF;f++){int one[1]={f}; Set s=mkset(one,1,12,E,mix(99,f)); double r=score(RS,&s),h=score(HC,&s); printf("%-12s random %.3f  hill %.3f  anneal %.3f\n",FN[f],r,h,score(SA,&s)); if(!(h>r))ok=0;} Ins p[L];u8 q[GN];dec(SA,p);enc(p,q); if(memcmp(q,SA,GN))ok=0; puts(ok?"SELFTEST PASS":"SELFTEST FAIL"); return !ok; }
 if(!strcmp(v[1],"tune")){ Set d=mkset(DEV,3,40,E,mix(atoi(v[2]),42)); printf("HC %.4f RANDOM %.4f\n",score(HC,&d),score(RS,&d)); {int q[5][2]={{6,4},{5,6},{6,6},{6,7},{7,7}};for(int i=0;i<5;i++){u8 g[GN];human(3,q[i][0],q[i][1],g);printf("WEAK k=%.0f %.4f\n",CT[q[i][0]]*CM[q[i][1]],score(g,&d));}} for(int k=1;k<=2;k++)for(int t=8;t<64;t++){u8 g[GN];human(1,t,k,g);double T=CT[t>>3]*CM[t&7]; if(T>0)printf("SA t0=%d T=%.4f k=%d %.4f\n",t,T,k,score(g,&d));} return 0;}
 if(!strcmp(v[1],"lineage")&&c>=7){ /* lineage <rep> <Bout> <gens> <per> <pilot|confirm> [hex drand salt] */
  int rep=atoi(v[2]),B=atoi(v[3]),G=atoi(v[4]),per=atoi(v[5]); int conf=!strcmp(v[6],"confirm"); u64 salt=0x1617;
  if(conf){ if(c<8){fprintf(stderr,"confirm split locked: needs the public drand salt\n");return 3;} salt=strtoull(v[7],0,16);}
  u64 base=mix(salt,rep+1); Set te=conf?mkset(CF,4,20,E,mix(base,777)):mkset(PT,2,40,E,mix(base,777)), td=mkset(DEV,3,24,E,mix(base,778));
  printf("{\"rep\":%d,\"kind\":\"ref\",\"G0\":[%.5f,%.5f],\"HC\":[%.5f,%.5f],\"SA\":[%.5f,%.5f]}\n",rep,score(G0,&td),score(G0,&te),score(HC,&td),score(HC,&te),score(SA,&td),score(SA,&te));
  u8 cur[NA][GN],hist[16][GN]; for(int a=0;a<NA;a++)memcpy(cur[a],G0,GN); memcpy(hist[0],G0,GN);
  for(int g=1;g<=G;g++){ Set dv=mkset(DEV,3,per,E,mix(base,g*10)),va=mkset(DEV,3,16,E,mix(base,g*10+1)); u64 sd=mix(base,g*10+2);
   for(int a=0;a<NA;a++){ u8 drv[GN],out[GN]; memcpy(drv,G0,GN);
    if(a==A_IGNITE)memcpy(drv,cur[a],GN); if(a==A_HHC)memcpy(drv,HC,GN); if(a==A_HSA)memcpy(drv,SA,GN); if(a==A_PLACEBO)shuf(cur[a],mix(sd,55),drv); if(a==A_RS)memcpy(drv,RS,GN); if(a==A_NOINH)memcpy(drv,cur[a],GN); if(a==A_FG1&&g>1)memcpy(drv,hist[1],GN);
    double gain; int ok=step(drv,a==A_NOINH?G0:cur[a],&dv,&va,B,sd,out,&gain); u64 ci=L_inner,cs=L_instr,co=L_outer,cc=L_cost; memcpy(cur[a],out,GN); if(a==A_IGNITE)memcpy(hist[g],out,GN);
    printf("{\"rep\":%d,\"kind\":\"lineage\",\"arm\":\"%s\",\"gen\":%d,\"promoted\":%d,\"val_gain\":%.5f,\"dev_fam\":%.5f,\"held_fam\":%.5f,\"inner_evals\":%llu,\"vm_instr\":%llu,\"outer_evals\":%llu,\"cost\":%llu,\"prog\":\"",rep,AN[a],g,ok,gain,score(cur[a],&td),score(cur[a],&te),(unsigned long long)ci,(unsigned long long)cs,(unsigned long long)co,(unsigned long long)cc); pr(cur[a]); printf("\"}\n"); fflush(stdout);}
   free(dv.I);free(va.I);}
  /* IGNITION TEST: every driver improves the same weak program W on the same instances, seeds and cost cap. Only the driver differs. */
  enum{Q=3}; Set dq[Q],vq[Q]; for(int q=0;q<Q;q++){dq[q]=mkset(DEV,3,per,E,mix(base,9100+q));vq[q]=mkset(DEV,3,16,E,mix(base,9200+q));}
  int at[L],ne=edits(hist[G],G0,at),key=-1,other=-1; u8 KEY[GN],OTH[GN],RED[GN]; memcpy(KEY,hist[G],GN); memcpy(OTH,hist[G],GN);
  if(ne){ Set ab=mkset(DEV,3,16,E,mix(base,9400)); double lo=1e9; for(int i=0;i<ne;i++){u8 t[GN];revert(hist[G],G0,at[i],t);double x=score(t,&ab);if(x<lo){lo=x;key=at[i];}} free(ab.I); revert(hist[G],G0,key,KEY);
   if(ne>1){Rng r={mix(base,9401)};do other=at[ri(&r,ne)];while(other==key);revert(hist[G],G0,other,OTH);} }
  random_edit(G0,ne,mix(base,9402),RED);
  printf("{\"rep\":%d,\"kind\":\"edits\",\"n\":%d,\"key_slot\":%d,\"other_slot\":%d}\n",rep,ne,key,other);
  double pv=0,pa=0,pe=0; u64 pi=0,ps=0,pc=0; 
  for(int d=0;d<G+7;d++){ const u8*src; char nm[32]; if(d<=G){src=hist[d];sprintf(nm,"GEN%d",d);} else {const u8*S[6]={HC,SA,RS,KEY,OTH,RED};const char*M[6]={"HUMAN_HC","HUMAN_SA","RANDOM_SEARCH","KEY_REVERTED","OTHER_REVERTED","RANDOM_EDIT"};src=S[d-G-1];strcpy(nm,M[d-G-1]);}
   int same=d>0&&d<=G&&!memcmp(hist[d],hist[d-1],GN); u8 drv[GN],out[GN]; memcpy(drv,src,GN); /* an unchanged driver is deterministic: reuse its result */
   if(!same){pv=pa=pe=0;pi=ps=pc=0; for(int q=0;q<Q;q++){double gain; step(drv,W,&dq[q],&vq[q],B,mix(base,9300+q),out,&gain); pi+=L_inner;ps+=L_instr;pc+=L_cost; pv+=gain/Q; pa+=score(out,&td)/Q; pe+=score(out,&te)/Q;}}
   printf("{\"rep\":%d,\"kind\":\"ignition\",\"driver\":\"%s\",\"trials\":%d,\"reused\":%d,\"val_gain\":%.5f,\"dev_fam\":%.5f,\"held_fam\":%.5f,\"inner_evals\":%llu,\"vm_instr\":%llu,\"cost\":%llu}\n",rep,nm,Q,same,pv,pa,pe,(unsigned long long)pi,(unsigned long long)ps,(unsigned long long)pc); fflush(stdout);}
  return 0;}
 return 1;}
#endif
