-- Staging model for res_country
-- Source: res_country

{{
    config(
        materialized='view',
        tags=['staging']
    )
}}

select *
from {{ source('tableau_prep_source', 'public_res_country') }}
