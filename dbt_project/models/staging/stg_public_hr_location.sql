-- Staging model for hr_location
-- Source: hr_location

{{
    config(
        materialized='view',
        tags=['staging']
    )
}}

select *
from {{ source('tableau_prep_source', 'public_hr_location') }}
