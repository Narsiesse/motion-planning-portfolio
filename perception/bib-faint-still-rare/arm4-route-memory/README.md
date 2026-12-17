# Arm 4 — Route memory: snowbank and free-space measurement by differencing

Arm 4 measures snowbanks and free space by differencing repeated passes over the same route: a clear pass as prior, a snow pass differenced against it, on Boreas data. CADC+ forms the second half of the design; the build note records that no download route for CADC+ has been published.

Verification checks on synthetic data recovered an inserted roadside bank as 20.00 m\u00b3 of new margin volume, against a control-pair floor of 4.63 m\u00b3; an identical-pass difference was exactly 0.000 m\u00b3, and a 0.3 m pose shift inflated new volume to 37.62 m\u00b3. No result on real Boreas data is recorded in this folder.

Entry point: `bib-routememory.ipynb`. Full record: `bib-routememory-build-note.md`.
