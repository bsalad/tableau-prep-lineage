-- Staging model for hr_contract (hcon)
-- Source: hr_contract (hcon)

{{
    config(
        materialized='view',
        tags=['staging']
    )
}}

select *
from {{ source('tableau_prep_source', 'public_hr_contract') }}
