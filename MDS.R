# You will additionally need to install gcc-fortran
install.packages("provenance", dependencies = TRUE) # install INDSCAL
library(provenance)

csv_data <- read.csv("./dissim-data.csv", header = TRUE, row.names = 1)
print(csv_data)
dmat <- as.matrix(csv_data)
print(dmat)
apVar <- as.counts(dmat)
print(apVar)

X <- indscal(apVar, type="ordinal")
print(X$delta)
print(X$cweights)
print(X$spp)
print(X)
plot(X, option="2", pos= TRUE, type="p", xaxt="s", yaxt="s", xlab="D1", ylab="D2", asp=1, pch=c(20, 0))
