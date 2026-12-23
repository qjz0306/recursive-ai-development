# Reproducibility and release notes

Software 1.0.0 implements the version 3 numerical model. The manuscript version and software version are independent. The review archive SHA-256 is `34b753567707f01b1dde0016d2f7e9d0c7e1b7ce367d397255c6440d4fd21e6d`.

- The three files in replication/ are unchanged. The archive produced both LF-terminated CSVs in results/. Section 7 examples outside the factorial grid are kept separate. At 109, the appendix reports 1,316 under a four-adoption cap in scaled units. Unrestricted R attains 1,320 in these units with five adoptions. Divide both by nine for scientific output.
- The new Python implementation uses the block recurrence, a predecessor graph grouped by exact bill and reconstruction of occupied slots. It does not read the result tables when solving. No random seeds are needed.
- The Space exporter copies a small explicit file list, writes source hashes and never contacts a hosting platform. Its static build packages the Python runtime locally. Both the Python and WebAssembly tests compare every winning cut mask with the original output.
- Run the commands in the root README and check that regenerating the SVG charts leaves the tree unchanged. The packaged solver does not bundle CSVs, the source checkout does.
- The project is not a preprint distribution. Review reports, administrative files, personal contacts, credentials and the article PDF are excluded.

Original code and documentation use MIT. The two CSVs use CC BY 4.0. No rights to the manuscript are granted. See space/THIRD_PARTY.md.
