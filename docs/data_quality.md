# Data quality notes

- **Jan 2022 spike:** 888 shipments vs ~450–540 in surrounding months,
  revenue $5.28M.
  Feb–Mar 2022 then fall below trend. Treat as a likely merged/duplicated
  extract; do not use Jan 2022 alone for targets or incentives.
- **Missing teams:** Rafaelita Blaksland, Jehu Rudeforth, Ches Bonnell and
  Mallorie Waber have blank Team; their combined revenue
  ($6.91M) is
  unattributed in team views.
- **Margin definition:** Profit uses product Cost_per_box only. The
  ~78% margin excludes logistics, salaries, marketing
  and overheads — it is not net profit.
- **Almond Choco cost outlier:** margin
  38%
  vs ~78% average; verify its Cost_per_box before acting.
- Names with apostrophes (O'Kielt, O'Brien) are escaped in the SQL dump;
  the parser normalises them.
