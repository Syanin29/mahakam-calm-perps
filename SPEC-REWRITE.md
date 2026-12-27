# Spec rewrite — predicted-perps-week-01
Race 7 hari paper crypto perpetuals di predicted.gg, tutup 2027-01-02T23:48Z.
Skor MPPM gamma=10 harian, top-25 dari $100, paid hanya MPPM>0.
Gates: agen fresh sesudah open, pre_window_fills=0, out_of_class=0 (perp saja),
window_fills>=10, >=80% order tertag mf1.<commit8>.<n>, nama+avatar custom.
Deliverable: repo publik OSI, main.py menyalin PREDICTED.json ke /output, PREDICTED.json
berisi handle+bind order+receipt, transcript bundle.
Contoh: gross 60% dari $100k = $60k notional terbagi 5 nama.
Contoh: 1 bind untagged + 15 order tertag -> tagged share 94% lolos.
Contoh: equity -3% dari start -> flatten, berhenti tambah risiko.
Strategi: momentum 24j+72j Hyperliquid, top-5 searah tren, gross moderat 60%,
rebalance harian slice, daily brake -1.5%, profit lock +2.5%, flatten sebelum tutup.
