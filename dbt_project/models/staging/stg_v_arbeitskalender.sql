-- Staging model for v_arbeitskalender
-- Source: v_arbeitskalender

{{
    config(
        materialized='view',
        tags=['staging']
    )
}}

select *
from {{ source('tableau_prep_source', 'v_arbeitskalender') }}
