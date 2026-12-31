# Rebuilding the PDFs

```bash
pip install -r requirements.txt
python report/make_figs.py        # figures, from the committed tables in baselines/
python report/build_report.py     # PhageCare_Pilot_Report_2.pdf
python report/build_agenda.py     # mentor_meeting_agenda.pdf
python report/build_protocol.py   # lab_protocol.pdf
```

The PDFs are written to the repository root and overwrite the committed ones. Set
`PHAGECARE_OUT=/some/folder` to write them elsewhere.

- Figures are drawn from `baselines/extra_baselines_results.csv`, `baselines/group_report_per_group.csv`
  and `baselines/threshold_sweep.png`. Regenerate those first with the scripts in `baselines/` if the analysis changes.
- The numbers in the report text are written into `build_report.py` by hand. After a new result
  (for example the Evo run), edit the text there, then rebuild. Nothing updates itself.
- `report/figs/` is generated and is not committed.
