from .report import run

r = run()
print(f"Kept {r['log']['kept']} of {r['log']['received']} responses; NPS {r['nps']:.0f}; "
      f"top driver: {r['top_driver']}; weakest item: {r['weakest']}")
print("Wrote output/report.md, output/charts/*.png and tableau/*.csv")
