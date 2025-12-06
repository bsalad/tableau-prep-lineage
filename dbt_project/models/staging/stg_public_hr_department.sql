-- Staging model for hr_department (hdep)
-- Source: hr_department (hdep)

{{
    config(
        materialized='view',
        tags=['staging']
    )
}}

select *
from {{ source('tableau_prep_source', 'public_hr_department') }}
