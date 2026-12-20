-- dbt mart: monthly incidents per facility
select r.facility_id, substr(i.incident_date,1,7) as month,
       count(*) as incidents,
       sum(case when i.severity='High' then 1 else 0 end) as high_severity
from {{ ref('stg_residents') }} r
join {{ source('senior_living','incidents') }} i using (resident_id)
group by 1,2
