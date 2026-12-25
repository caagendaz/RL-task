suppressMessages(library(DESeq2)); library(jsonlite)
s <- read.delim("samples.tsv", stringsAsFactors=FALSE)
s$group <- paste0(s$strain, ifelse(s$treatment=="none","_ctl","_atp"))
cts <- sapply(s$run, function(r){ d <- read.delim(file.path("out",r,"counts.txt"), comment.char="#"); setNames(d[[7]], d$Geneid)})
colnames(cts) <- s$sample
write.csv(cts, "counts_matrix.csv")
print(colSums(cts)); print(dim(cts))
run <- function(a,b){ k <- s$group %in% c(a,b)
  cd <- data.frame(group=factor(s$group[k], levels=c(b,a)), row.names=s$sample[k])
  dds <- DESeq(DESeqDataSetFromMatrix(cts[,k], cd, ~group), quiet=TRUE)
  as.data.frame(results(dds, contrast=c("group",a,b))) }
wt <- run("WT_atp","WT_ctl"); nt <- run("NTT1_atp","NTT1_ctl"); st <- run("NTT1_ctl","WT_ctl")
save(wt,nt,st,file="res.RData")
sig <- function(r) !is.na(r$padj) & r$padj <= 0.05
nom <- !is.na(st$pvalue) & st$pvalue < 0.05
a <- list(
 wt_atp_deg=sum(sig(wt)), wt_atp_up=sum(sig(wt)&wt$log2FoldChange>0), wt_atp_down=sum(sig(wt)&wt$log2FoldChange<0),
 ntt_atp_deg=sum(sig(nt)), ntt_atp_up=sum(sig(nt)&nt$log2FoldChange>0), ntt_atp_down=sum(sig(nt)&nt$log2FoldChange<0),
 shared_up=sum(sig(wt)&wt$log2FoldChange>0&sig(nt)&nt$log2FoldChange>0),
 shared_down=sum(sig(wt)&wt$log2FoldChange<0&sig(nt)&nt$log2FoldChange<0),
 strain_nominal=sum(nom), strain_nominal_up=sum(nom&st$log2FoldChange>0), strain_nominal_down=sum(nom&st$log2FoldChange<0))
g <- c(RGS2="YOR107W",GPA2="YER020W",TPK1="YJL164C",YAK1="YJL141C",MSN4="YKL062W")
for (n in names(g)) { a[[paste0("lfc_wt_",n)]] <- wt[g[n],"log2FoldChange"]; a[[paste0("lfc_ntt_",n)]] <- nt[g[n],"log2FoldChange"] }
a$strain_fdr_info <- NULL
cat("strain padj<0.05:", sum(sig(st)), "\n")
write(toJSON(a, auto_unbox=TRUE, digits=NA, pretty=TRUE), "answers.json"); print(unlist(a))
