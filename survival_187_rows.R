# Mixed-effects Cox model of catching the prey (Table 2, Figure 3). Run from the folder that contains Output/.
# usage: Rscript survival_187_rows.R <folder for the figure (and optional R library "lib")> <path to PREZSCOREFRAMECHASE.csv>
S<-commandArgs(TRUE)[1];.libPaths(c(file.path(S,'lib'),.libPaths()));suppressMessages({library(survival);library(coxme);library(ggplot2)})
P<-commandArgs(TRUE)[2]  # path to PREZSCOREFRAMECHASE.csv
p<-read.csv(P);names(p)[7]<-'ok';k<-c('Dyad','Participant','Event');v<-c('Distance.between.self.and.prey','Distance.between.self.and.other','Scaled.self.facing.prey','Scaled.self.facing.other','Speed','Heart.Rate.self','Breathing.Rate.self','Time')
d<-read.csv('Output/behaviour_frame_same_rows.csv');d$Speed<-d$speed
p$raw<-p$Distance.between.self.and.prey;a<-merge(d[,c(k,v)],p[,c(k,'ok','Hunting.Success','raw')],by=k)
for(x in v)a[[x]]<-as.numeric(scale(a[[x]]));a$dist<-a[[v[1]]];sdb<-sd(a$raw);cat('rows',nrow(a),'participants',length(unique(a$Participant)),'dyads',length(unique(a$Dyad)),'caught',sum(a$ok),'SD blocks',sdb,'\n')
a$Dyad<-factor(a$Dyad);a$Participant<-factor(a$Participant);a$DT<-factor(paste(a$Dyad,a$Event))
rhs<-paste(c('dist',v[-1]),collapse='+');Y<-'Surv(Hunting.Success,ok)~'
sh<-function(b,se,l)cat(l,': HR/SD',exp(b),exp(b-1.96*se),exp(b+1.96*se),' HR/block',exp(b/sdb),exp((b-1.96*se)/sdb),exp((b+1.96*se)/sdb),' p',2*pnorm(-abs(b/se)),'\n')
go<-function(re,l,D=a)tryCatch({m<-coxme(as.formula(paste(Y,rhs,re)),D);sh(fixef(m)[1],sqrt(as.matrix(vcov(m))[1,1]),l);print(unlist(VarCorr(m)));m},error=function(e)cat(l,'ERR',conditionMessage(e),'\n'))
m1<-go('+(1|Dyad)+(1|Participant)','MAIN dyad+participant intercepts');print(m1)
go('+(1|Dyad)+(1|Participant)+(1|DT)','plus dyad-trial')->z2
f<-coxph(as.formula(paste(Y,rhs,'+cluster(Dyad)')),a);s<-summary(f)$coef['dist',];print(s);sh(s[1],s[4],'cluster-robust by dyad')
f0<-coxph(as.formula(paste(Y,rhs)),a);print(cox.zph(f0))
q<-a[a$raw<=23,];go('+(1|Dyad)+(1|Participant)','<=23 blocks n174',q)->z3;s<-summary(coxph(as.formula(paste(Y,rhs,'+cluster(Dyad)')),q))$coef['dist',];sh(s[1],s[4],'<=23 cluster')
D<-round(quantile(a$raw,c(.1,.5,.9)));print(D);tt<-0:60;Z<-(D-mean(a$raw))/sdb
cur<-function(x){f<-coxph(as.formula(paste(Y,rhs)),x);nd<-a[rep(1,3),];nd[,v[-1]]<-0;nd$dist<-Z;1-summary(survfit(f,nd),times=tt,extend=TRUE)$surv}
est<-cur(a);set.seed(1);ids<-levels(a$Dyad);B<-list()
for(i in 1:500){x<-do.call(rbind,lapply(sample(ids,replace=TRUE),function(u)a[a$Dyad==u,]));r<-tryCatch(suppressWarnings(cur(x)),error=function(e)NULL);if(!is.null(r)&&all(is.finite(r)))B[[length(B)+1]]<-r};cat('boot',length(B),'\n');arr<-simplify2array(B)
g<-do.call(rbind,lapply(1:3,function(i)data.frame(t=tt,y=est[,i],lo=apply(arr[,i,],1,quantile,.025),hi=apply(arr[,i,],1,quantile,.975),D=sprintf('%s (%g blocks)',c('Closer','Typical','Further')[i],D[i]))));g$D<-factor(g$D,levels=unique(g$D));print(g[g$t==60,])
cl<-c('#86b6ef','#2a78d6','#104281')
o<-ggplot(g,aes(t,y*100,colour=D,fill=D))+geom_ribbon(aes(ymin=lo*100,ymax=hi*100),alpha=.13,colour=NA)+geom_step(linewidth=1.3)+scale_colour_manual('Distance to prey',values=cl)+scale_fill_manual('Distance to prey',values=cl)+scale_x_continuous(breaks=seq(0,60,10))+coord_cartesian(ylim=c(0,100))+labs(x='Time since trial start (seconds)',y='Predicted chance prey has been caught (%)')+theme_classic(base_size=16,base_family='Helvetica')+theme(legend.position='inside',legend.position.inside=c(.22,.85),legend.background=element_blank(),axis.text=element_text(colour='black'))
ggsave(file.path(S,'Survival_187_preview.png'),o,width=7.6,height=6.6,dpi=200)
