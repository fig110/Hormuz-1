#!/usr/bin/env Rscript
# GATE 1 — TVP-VAR connectedness estimation (Antonakakis-Chatziantoniou-Gabauer).
#
# Reads the committed levels panel (connectedness/data/raw/gate1/panel_levels.csv),
# computes daily log-returns, estimates the time-varying connectedness network, and
# writes the NET-directional connectedness series (TO minus FROM) per node + the
# total connectedness index (TCI). Estimation is DECOUPLED from plotting and from
# the gate test: this script writes committed CSVs; the gate test reads them.
#
# NO data is fabricated. If the panel is absent (fetch not yet run / blocked) this
# script STOPS LOUD naming the missing input — it does not synthesise data.
#
# Usage: ~/micromamba/envs/renv/bin/Rscript gate1_estimate.R [panel_csv] [out_dir]

suppressPackageStartupMessages({library(ConnectednessApproach); library(zoo)})

args <- commandArgs(trailingOnly = TRUE)
here <- tryCatch(dirname(sub("^--file=", "", grep("^--file=", commandArgs(FALSE), value = TRUE))),
                 error = function(e) ".")
CONN <- normalizePath(file.path(here, "..", ".."), mustWork = FALSE)
panel_csv <- if (length(args) >= 1) args[1] else file.path(CONN, "data/raw/gate1/panel_levels.csv")
out_dir   <- if (length(args) >= 2) args[2] else file.path(CONN, "results")
dir.create(out_dir, showWarnings = FALSE, recursive = TRUE)

if (!file.exists(panel_csv)) {
  stop(sprintf(paste0("\n", strrep("=", 70),
    "\nMISSING INPUT — panel not found: %s\nRun gate1_fetch.py first (Gate-1 data fetch).",
    " NO data synthesised.\n", strrep("=", 70), "\n"), panel_csv), call. = FALSE)
}

# --- build returns matrix (log-returns; drop missing, never interpolate) ---
raw <- read.csv(panel_csv, check.names = FALSE)
dates <- as.Date(raw[[1]])
lev <- as.matrix(raw[, -1, drop = FALSE])
storage.mode(lev) <- "double"
lev <- zoo(lev, order.by = dates)
ret <- diff(log(lev)) * 100                 # daily % log-returns
ret <- ret[stats::complete.cases(ret), ]    # common trading days only (no fabrication)
cat(sprintf("returns panel: %d days x %d nodes (%s .. %s)\n",
            nrow(ret), ncol(ret), min(index(ret)), max(index(ret))))
stopifnot(nrow(ret) > 250, all(c("GOLD_GCF","DEXJPUS") %in% colnames(ret)))

# --- TVP-VAR connectedness (ACG 2020 defaults: VAR(1), 10-step GFEVD, kappa .99) ---
ca <- ConnectednessApproach(
  ret, model = "TVP-VAR", connectedness = "Time",
  nlag = 1, nfore = 10,
  VAR_config = list(TVPVAR = list(kappa1 = 0.99, kappa2 = 0.99, prior = "BayesPrior"))
)

# --- extract dynamic NET directional connectedness (TO - FROM) per node ---
net <- ca$NET                               # time x k (zoo/matrix)
net <- zoo(as.matrix(net), order.by = index(ret)[seq_len(nrow(as.matrix(net)))])
colnames(net) <- colnames(ret)
net_df <- data.frame(date = index(net), as.data.frame(net), check.names = FALSE)
net_path <- file.path(out_dir, "gate1_net_directional.csv")
write.csv(net_df, net_path, row.names = FALSE)

tci <- ca$TCI
tci_df <- data.frame(date = index(ret)[seq_len(NROW(tci))], TCI = as.numeric(tci))
tci_path <- file.path(out_dir, "gate1_tci.csv")
write.csv(tci_df, tci_path, row.names = FALSE)

cat(sprintf("wrote %s (%d rows) and %s\n", net_path, nrow(net_df), tci_path))
cat(sprintf("R %s | ConnectednessApproach %s\n",
            as.character(getRversion()), as.character(packageVersion("ConnectednessApproach"))))
