import duckdb,sys
c=duckdb.connect('ch.duckdb')
c.execute("create or replace table ch as select * from read_csv('dl/ch/BasicCompanyData-2026-12-27-part1_7.csv',all_varchar=true,strict_mode=false,null_padding=true)")
print(c.sql("select count(*),min(CompanyName),max(CompanyName) from ch").fetchall())
cols=[r[0] for r in c.sql("describe ch").fetchall()];print(cols)
num=[x for x in cols if 'CompanyNumber' in x][0]
print(c.sql(f'select left("{num}",2) p,count(*) from ch group by 1 order by 2 desc limit 12').fetchall())
