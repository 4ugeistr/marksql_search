SELECT inv.DOC_ID,
t100a.TERM,
t245a.TERM,
t260b.TERM,
t260c.TERM,
t546a.TERM,
siglas.SHORTNAME,
count(*) as QTY

FROM [combined_catalog].[dbo].[DOC]

inner JOIN combined_catalog.dbo.IDX100aX as t100ax on doc.DOC_ID=t100ax.DOC_ID
inner JOIN combined_catalog.dbo.IDX100a as t100a on t100a.IDX_ID=t100ax.IDX_ID and t100a.TERM != ' <null>'

inner JOIN combined_catalog.dbo.IDX245aX as t245ax on doc.DOC_ID=t245ax.DOC_ID
inner JOIN combined_catalog.dbo.IDX245a as t245a on t245a.IDX_ID=t245ax.IDX_ID and t245a.TERM != ' <null>'

inner JOIN combined_catalog.dbo.IDX260bX as t260bx on doc.DOC_ID=t260bx.DOC_ID
inner JOIN combined_catalog.dbo.IDX260b as t260b on t260b.IDX_ID=t260bx.IDX_ID and t260b.TERM != ' <null>'

inner JOIN combined_catalog.dbo.IDX260cX as t260cx on doc.DOC_ID=t260cx.DOC_ID
inner JOIN combined_catalog.dbo.IDX260c as t260c on t260c.IDX_ID=t260cx.IDX_ID and t260c.TERM != ' <null>'

inner JOIN combined_catalog.dbo.IDX546aX as t546ax on doc.DOC_ID=t546ax.DOC_ID
inner JOIN combined_catalog.dbo.IDX546a as t546a on t546a.IDX_ID=t546ax.IDX_ID and t546a.TERM != ' <null>'

inner join combined_catalog.dbo.INV on INV.DOC_ID = doc.DOC_ID
left join combined_catalog.dbo.siglas on INV.SIGLA_ID = siglas.ID

where 1=1
and lower(t100a.TERM) like '%пушкін%'
group by 
inv.DOC_ID,
t100a.TERM,
t245a.TERM,
t260b.TERM,
t260c.TERM,
t546a.TERM,
siglas.SHORTNAME
