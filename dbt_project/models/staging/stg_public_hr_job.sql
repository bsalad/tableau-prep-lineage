-- Staging model for hr_job (hjob)
-- Source: hr_job (hjob)

{{
    config(
        materialized='view',
        tags=['staging']
    )
}}

select *
from {{ source('tableau_prep_source', 'public_hr_job') }}
