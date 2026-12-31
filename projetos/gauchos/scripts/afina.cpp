// afina <pista.trk> carro campo=valor ... : volta do piloto automatico com a ficha mexida
#include <cstdio>
#include <cstring>
#include <map>
#include <string>
#include "car.h"
#include "autopilot.h"
#include "race.h"
int main(int n,char**a){Track t;std::string e;if(!t.load(a[1],e))return 9;CarSpec c=rede::modelo(a[2])->faz();std::map<std::string,double*>P={{"mass",&c.mass},{"mu",&c.mu},{"cla",&c.cla},{"cda",&c.cda},{"power",&c.power},{"torque",&c.torque_max},{"traciona",&c.traciona},{"uso",&c.uso},{"freia",&c.freia},{"af",&c.aero_front},{"front",&c.front},{"arb_f",&c.arb_f},{"arb_r",&c.arb_r},{"bf",&c.brake_front},{"cg",&c.cg},{"tc",&c.tc},{"izz",&c.izz},{"brake",&c.brake}};
for(int i=3;i<n;i++){char*q=std::strchr(a[i],'=');*q=0;if(!strcmp(a[i],"top")){double k=c.gear[5]*atof(q+1);double g0=c.gear[0];for(int j=0;j<6;j++)c.gear[j]=0;double T=atof(q+1);double v[6];for(int j=0;j<6;j++){v[j]=T*(.40+.60*std::pow(j/5.,.92));c.gear[j]=c.rpm_max*2*3.14159265/60*c.rr/(v[j]/3.6);}continue;}*P.at(a[i])=atof(q+1);}
Car k;k.c=c;k.reset(t,t.length()-60,0,40);Autopilot p;p.prepare(t,k.c);p.race=true;p.pace=.92;double T=0,vm=0,fo=0,sl=0;int tr=0,g=k.gear;while(T<260&&k.laps<3){k.step(t,p.drive(t,k),.0005);T+=.0005;vm=std::max(vm,k.speed());fo+=(k.wh[0].grass&&k.wh[2].grass)?.0005:0;if(k.gear!=g&&k.gear){tr++;g=k.gear;}}
std::printf("%.2f s %3.0f km/h %d trocas fora %.1f voltas %d |",k.last_lap,vm*3.6,tr,fo,k.laps);for(int i=3;i<n;i++)std::printf(" %s=%s",a[i],a[i]+strlen(a[i])+1);puts("");}
