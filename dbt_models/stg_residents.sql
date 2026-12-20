-- dbt staging model: clean types, drop impossible values
select resident_id, facility_id, age, care_level,
       date(admit_date) as admit_date, date(discharge_date) as discharge_date
from {{ source('senior_living','residents') }}
where age between 0 and 120
