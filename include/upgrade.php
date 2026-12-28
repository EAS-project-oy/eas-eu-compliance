<?php

// prevent running without WordPress
if ( !defined( 'ABSPATH') ) exit;

function eascompliance_upgrade_init()
{
	global $wpdb;

	$wpdb->query("
        CREATE TABLE IF NOT EXISTS {$wpdb->prefix}eascompliance_product_locations 
        (
              product_id int NOT NULL
            , location_id int NOT NULL
        )
    ");

	if ($wpdb->last_error) {
		throw new Exception($wpdb->last_error);
	}

	$wpdb->query("
        CREATE TABLE IF NOT EXISTS {$wpdb->prefix}eascompliance_locations (
              location_id int NOT NULL AUTO_INCREMENT
            , location_name varchar(100)
            , location_country varchar(2) NOT NULL
            , location_full_address varchar(1000)                                                 
            , location_delivery_countries varchar(100)                                    
            , PRIMARY KEY (location_id)
        )
    ");

	if ($wpdb->last_error) {
		throw new Exception($wpdb->last_error);
	}
}

function eascompliance_upgrade_wp135_location_delivery_countries()
{
	global $wpdb;

	$wpdb->query("
        ALTER TABLE {$wpdb->prefix}eascompliance_locations MODIFY location_delivery_countries varchar(10000)
    ");

	if ($wpdb->last_error) {
		throw new Exception($wpdb->last_error);
	}
}


function eascompliance_upgrade_wp196_session_data()
{
	global $wpdb;

	$wpdb->query("
        CREATE TABLE IF NOT EXISTS {$wpdb->prefix}eascompliance_session_data
        (
			  session_data_id int NOT NULL AUTO_INCREMENT
			, session_id varchar(100) NOT NULL
			, session_key varchar(1000) NOT NULL
			, session_key_type varchar(100) NOT NULL
			, session_value MEDIUMTEXT NULL
          	, PRIMARY KEY (session_data_id)
        )
    ");

	if ($wpdb->last_error) {
		throw new Exception($wpdb->last_error);
	}

}


function eascompliance_upgrade_wp267_show_payment_methods()
{

    update_option('easproj_show_payment_methods', 'yes');

}


function eascompliance_upgrade_eid1341_session_data_mediumtext()
{

    global $wpdb;

    $wpdb->query("
        ALTER TABLE {$wpdb->prefix}eascompliance_session_data MODIFY session_value MEDIUMTEXT
    ");

    if ($wpdb->last_error) {
        throw new Exception($wpdb->last_error);
    }

    // check if indexes exist
    $res = $wpdb->get_results($wpdb->prepare("
        SELECT COUNT(*) AS cnt FROM information_schema.statistics WHERE TABLE_NAME='{$wpdb->prefix}eascompliance_session_data' AND INDEX_NAME IN (%s, %s)
      ", 'IX_sesssion_id', 'IX_sesssion_key'), ARRAY_A);
    if ($wpdb->last_error) {
        throw new Exception($wpdb->last_error);
    }

    $cnt = $res[0]['cnt'];
    if ($cnt > 0) {
        return;
    }

    $wpdb->query("
        CREATE INDEX IX_sesssion_id ON {$wpdb->prefix}eascompliance_session_data(session_id)
    ");

    if ($wpdb->last_error) {
        throw new Exception($wpdb->last_error);
    }

    $wpdb->query("
        CREATE INDEX IX_sesssion_key ON {$wpdb->prefix}eascompliance_session_data(session_key)
    ");

    if ($wpdb->last_error) {
        throw new Exception($wpdb->last_error);
    }

}
