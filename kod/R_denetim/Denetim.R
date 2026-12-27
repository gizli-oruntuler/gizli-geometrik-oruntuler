# Nonogram | Bağımsız mantıksal denetim. UTF-8, yalnızca temel R dağıtımı.
# Çalıştırma: Rscript Denetim.R  veya RStudio'da Source.
# Çıktılar çalışma dizinindeki yeni bir klasöre yazılır. Girdi dosyası gerekmez.
# Referans: Ruangwises, arXiv:2106.14020, Bölüm 3.1–3.3.
# Fiziksel ölçüm, karıştırma dağılımı veya sıfır bilgi ispatı testi değildir.
main <- function(){
 out <- tempfile("denetim_",tmpdir=getwd())
 stopifnot(dir.create(out))
 savecsv <- function(x,n) write.csv2(x,file.path(out,paste0(n,".csv")),row.names=FALSE,fileEncoding="UTF-8")
 bits <- function(j,n) as.integer(intToBits(j))[seq_len(n)]
 join <- function(x) paste(x,collapse="")
 # Bağımsız referans: ardışık siyah dizilerinin uzunlukları.
 clue <- function(v){ r <- rle(v); r$lengths[r$values==1] }
 # Boş ipucu dahil tüm sığan sıralı ipuçları, desenden bağımsız üretilir.
 hints <- function(n){
   z <- list(integer())
   if(n>0) for(k in seq_len(n)) for(q in hints(n-k-1L)) z[[length(z)+1L]] <- c(k,q)
   z
 }
 # 0=beyaz, 1=siyah, 2=işaretli siyah. Tek sınır kartına göre yön sabittir.
 # Döngüsel kaydırmalar sınır kartına göre aynı duruma indirgenir.
 # Her aşamada aynı diziyi veren seçimler birleştirilir. Başarısız dallar
 # elenir. Kabul için en az bir başarılı seçim dizisinin bulunması yeterlidir.
 memo <- new.env(parent=emptyenv())
 step <- function(s,k){
   id <- paste(s,k,sep=":")
   if(!is.null(memo[[id]])) return(memo[[id]])
   if(k==0L){
     ix <- gregexpr("0",s,fixed=TRUE)[[1]]
     ix <- ix[ix>0]
     v <- if(length(ix)) paste0(substring(s,1,ix-1L),substring(s,ix+1L))
     if(!length(ix)) v <- character()
   } else {
     # Örtüşen 0 1...1 0 pencereleri de dahil tüm seçimler.
     ix <- gregexpr(paste0("(?=0",strrep("1",k),"0)"),s,perl=TRUE)[[1]]
     ix <- ix[ix>0]
     v <- if(length(ix)) paste0(substring(s,1,ix),strrep("2",k),substring(s,ix+k+1L)) else character()
   }
   memo[[id]] <- unique(v)
 }
 test <- function(s,x){
   states <- paste0("0",s,"0")
   for(k in x){
     states <- unique(unlist(lapply(states,step,k=k),use.names=FALSE))
     if(!length(states)) return(1L)
   }
   for(i in seq_len(nchar(s)-sum(x)-length(x)+1L)){
     states <- unique(unlist(lapply(states,step,k=0L),use.names=FALSE))
     if(!length(states)) return(2L)
   }
   target <- if(length(x)) paste0("0",paste(strrep("2",x),collapse="0"),"0") else "0"
   if(target %in% states) 0L else 3L
 }
 report <- list()
 for(n in 1:9){
   x <- hints(n)
   labels <- vapply(x,function(a) if(length(a)) paste(a,collapse=",") else "bos","")
   stopifnot(!anyDuplicated(labels))
   rows <- lapply(0:(2^n-1),function(j){
     v <- bits(j,n); s <- join(v); ref <- clue(v)
     expected <- vapply(x,identical,logical(1),y=ref)
     stopifnot(sum(expected)==1)
     stage <- vapply(x,function(a)test(s,a),integer(1))
     data.frame(n=n,dogru=s,ipucu=labels,beklenen=expected,kabul=stage==0,ret_asamasi=stage)
   })
   a <- do.call(rbind,rows); names(a)[2] <- "dogru"
   savecsv(a,paste0("ciftler_",n))
   report[[n]] <- with(a,data.frame(boy=n[1],cift=nrow(a),kabul=sum(kabul),ret=sum(!kabul),
      hatali_kabul=sum(kabul & !beklenen),hatali_ret=sum(!kabul & beklenen),
      ret1=sum(ret_asamasi==1),ret2=sum(ret_asamasi==2),ret3=sum(ret_asamasi==3)))
   message("Doğru uzunluğu tamamlandı: ",n)
 }
 A <- do.call(rbind,report);savecsv(A,"dogru_ozeti");print(colSums(A[-1]))
 # Karedeki sekiz dönüşüm ve özdeşlik dışı eleman içeren dokuz alt grup.
 groups <- list(C2=c(1,3),C4=1:4,dusey=c(1,5),yatay=c(1,6),ana=c(1,7),
    ters=c(1,8),D2=c(1,3,5,6),D2_kosegen=c(1,3,7,8),D4=1:8)
 grid <- list()
 for(n in 2:6){
   M <- matrix(seq_len(n*n),n,byrow=TRUE); u <- n:1
   P <- list(M,t(M)[,u],M[u,u],t(M)[u,],M[,u],M[u,],t(M),t(M)[u,u])
   lines <- function(m)rbind(m,t(m))
   L <- lines(M)
   # Her doğru maskesinin düz ve ters okunan ipuçlarını ayrı hesapla.
   code <- function(v) as.integer(paste0("1",join(clue(v))))
   forward <- vapply(0:(2^n-1),function(j)code(bits(j,n)),integer(1))
   backward <- vapply(0:(2^n-1),function(j)code(rev(bits(j,n))),integer(1))
   for(g in names(groups)){
     maps <- P[groups[[g]]]
     ids <- Reduce(pmin,lapply(maps,function(m) as.vector(t(m))))
     orbit <- match(ids,unique(ids)); b <- max(orbit)
     # Her yönlü doğrunun görüntüsünü ve okuma yönünü belirle.
     rel <- do.call(rbind,lapply(maps,function(m){
       B <- lines(m)
       do.call(rbind,lapply(seq_len(2*n),function(i){
         j <- which(apply(L,1,function(x)all(sort(B[i,])==x)))
         stopifnot(length(j)==1L)
         c(i,j,as.integer(B[i,1]!=L[j,1]))
       }))
     }))
     reps <- unique(vapply(seq_len(2*n),function(i) min(rel[rel[,1]==i,2]),numeric(1)))
     rel <- unique(rel[rel[,1] %in% reps,,drop=FALSE])
     # Satır öncelikli temsilciden ipuçlarını taşı. Aynı hedef için iki
     # farklı ipucu üretilirse açık uyumluluk koşulu sağlanmamaktadır.
     run <- function(o){
       N <- 2^max(o); bad <- conflict <- 0
       for(start in seq(0,N-1,by=32768)){
         j <- as.integer(start:min(start+32767,N-1))
         masks <- lapply(seq_len(2*n),function(i){
           z <- integer(length(j))
           for(k in seq_len(n)) z <- z+bitwShiftL(bitwAnd(bitwShiftR(j,o[L[i,k]]-1L),1L),k-1L)
           z+1L
         })
         actual <- lapply(masks,function(z)forward[z])
         assigned <- vector("list",2*n); ok <- pass <- rep(TRUE,length(j))
         for(k in seq_len(nrow(rel))){
           a <- rel[k,1]; t <- rel[k,2]
           want <- if(rel[k,3]==1) backward[masks[[a]]] else actual[[a]]
           if(is.null(assigned[[t]])) assigned[[t]] <- want else ok <- ok & assigned[[t]]==want
           pass <- pass & actual[[t]]==want
         }
         stopifnot(all(lengths(assigned)>0))
         conflict <- conflict+sum(!ok); bad <- bad+sum(ok & !pass)
       }
       c(N,conflict,bad)
     }
     z <- run(orbit)
     # Negatif kontrol: değişmezlik zorunluluğunu kaldır, tüm desenleri tara.
     q <- if(n<=4) run(seq_len(n*n)) else rep(NA_real_,3)
     grid[[length(grid)+1L]] <- data.frame(n=n,grup=g,yorunge=b,temsilci=length(reps),
       degismez=z[1],uyumsuz=z[2],ihlal=z[3],serbest=q[1],serbest_uyumsuz=q[2],serbest_ihlal=q[3])
   }
 }
 B <- do.call(rbind,grid);savecsv(B,"aktarim")
 totals <- c(colSums(A[-1]),colSums(B[c("degismez","uyumsuz","ihlal","serbest","serbest_uyumsuz","serbest_ihlal")],na.rm=TRUE))
 print(totals);savecsv(data.frame(olcut=names(totals),deger=totals),"toplam")
 writeLines(capture.output(sessionInfo()),file.path(out,"R_oturumu.txt"))
 message("Çıktılar: ",out)
 # Rapor sayıları yalnızca hesaplamadan sonra karşılaştırılır.
 stopifnot(sum(A$cift)==65944,sum(A$kabul)==1022,sum(A$ret)==64922,
   !any(A$hatali_kabul),!any(A$hatali_ret),sum(B$degismez)==5129694,
   all(B$uyumsuz==0),all(B$ihlal==0),sum(B$serbest_ihlal,na.rm=TRUE)==492488)
 invisible(totals)
}
main()
