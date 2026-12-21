# Reference solution, part 2: gene counts -> answers.json.
# Usage: Rscript answers.R <counts.csv with columns S01..S12> <questions.json> <out answers.json> [pooled]
# With `pooled`, one model is fitted to all 12 samples: the plausible method that the notes rule out.
suppressMessages({library(DESeq2); library(jsonlite)})
a <- commandArgs(TRUE)
x <- read.csv(a[1], row.names = 1, check.names = FALSE)
rownames(x) <- gsub("_", "-", rownames(x))
x <- round(as.matrix(x[, 1:12]))
pooled <- length(a) > 3 && a[4] == "pooled"
grp <- rep(c("WT", "WT_ATP", "NTT", "NTT_ATP"), each = 3)
if (pooled) { dall <- DESeqDataSetFromMatrix(x, data.frame(g = factor(grp)), ~g); dall <- suppressMessages(DESeq(dall, quiet = TRUE)) }
fit <- function(num, den) {
  if (pooled) return(as.data.frame(results(dall, contrast = c("g", num, den))))
  ix <- c(which(grp == den), which(grp == num))
  d <- DESeqDataSetFromMatrix(x[, ix], data.frame(g = factor(rep(c("c", "t"), each = 3))), ~g)
  as.data.frame(results(suppressMessages(DESeq(d, quiet = TRUE))))
}
wt <- fit("WT_ATP", "WT"); nt <- fit("NTT_ATP", "NTT"); sv <- fit("NTT", "WT")
sig <- function(r) !is.na(r$padj) & r$padj <= 0.05
up <- function(r) rownames(r)[sig(r) & r$log2FoldChange > 0]; dn <- function(r) rownames(r)[sig(r) & r$log2FoldChange < 0]
nom <- !is.na(sv$pvalue) & sv$pvalue < 0.05
ans <- list(
  wt_atp_deg = sum(sig(wt)), wt_atp_up = length(up(wt)), wt_atp_down = length(dn(wt)),
  ntt_atp_deg = sum(sig(nt)), ntt_atp_up = length(up(nt)), ntt_atp_down = length(dn(nt)),
  shared_up = length(intersect(up(wt), up(nt))), shared_down = length(intersect(dn(wt), dn(nt))),
  strain_nominal = sum(nom), strain_nominal_up = sum(nom & sv$log2FoldChange > 0), strain_nominal_down = sum(nom & sv$log2FoldChange < 0),
  strain_fdr = sum(!is.na(sv$padj) & sv$padj < 0.05))
q <- fromJSON(a[2], simplifyDataFrame = FALSE)
for (it in q) if (!is.null(it$gene_id)) {
  r <- if (it$comparison == "wt_atp") wt else nt
  ans[[it$id]] <- r[it$gene_id, "log2FoldChange"]
}
write(toJSON(ans, auto_unbox = TRUE, digits = 10, pretty = TRUE), a[3])
