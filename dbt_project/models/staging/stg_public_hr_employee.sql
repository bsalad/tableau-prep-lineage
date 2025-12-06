-- Staging model for hr_employee (hemp)
-- Source: hr_employee (hemp)

{{
    config(
        materialized='view',
        tags=['staging']
    )
}}

select *
from {{ source('tableau_prep_source', 'public_hr_employee') }}
