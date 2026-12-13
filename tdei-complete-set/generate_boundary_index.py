import geopandas as gpd
import pandas as pd
import json
import argparse
import os

'''
This script generates an index file for a given boundary GeoJSON file.
The index file contains metadata such as name, upload date, version, TDEI dataset ID,
quality report URLs, and bounding box coordinates for each feature in the GeoJSON.
Input:
    - boundary GeoJSON file containing features with metadata and geometry.
Output:
    - JSON index file with metadata and bounding box for each feature.
'''


def parse_args():
    parser = argparse.ArgumentParser(description="Generate Index file for boundary geojson")
    parser.add_argument("-b","--boundary_file", default="washington_dataset_boundaries.geojson")
    parser.add_argument("-o","--output_index", default="washington_dataset_boundaries_index.json")
    return parser.parse_args()


def main():
    args = parse_args()
    boundary_file = args.boundary_file
    output_path = args.output_index
    # Check for file
    if not os.path.exists(boundary_file):
        print(f"Boundary file {boundary_file} does not exist.")
        return
    boundary_gdf = gpd.read_file(boundary_file)
    required_columns = ['name', 'tdei_dataset_id', 'geometry', 'upload_date', 'version']
    report_url_columns = [
        'tcat_quality_report_url_html',
        'tcat_quality_report_url_pdf',
        'tcat_quality_report_url',
    ]
    available_report_url_columns = [
        column for column in report_url_columns if column in boundary_gdf.columns
    ]
    boundary_gdf_clipped = boundary_gdf[
        required_columns + available_report_url_columns
    ].copy()
    boundary_gdf_clipped['upload_date'] = pd.to_datetime(boundary_gdf_clipped['upload_date']).dt.strftime('%Y-%m-%dT%H:%M:%S%z') #2026-02-03T14:13:45.183Z
    geojson_data = boundary_gdf_clipped.to_json(show_bbox=True)
    geojson_json_data = json.loads(geojson_data)
    features = geojson_json_data['features']
    index_items = []
    for feature in features:
        index_item = {
            "name": feature['properties']['name'],
            "upload_date": feature['properties']['upload_date'],
            "version": feature['properties']['version'],
            "tdei_dataset_id": feature['properties']['tdei_dataset_id'],
            "tcat_quality_report_url": feature['properties']['tcat_quality_report_url'] if 'tcat_quality_report_url' in feature['properties'] else None,
            "tcat_quality_report_url_pdf": feature['properties']['tcat_quality_report_url_pdf'] if 'tcat_quality_report_url_pdf' in feature['properties'] else None,
            "tcat_quality_report_url_html": feature['properties']['tcat_quality_report_url_html'] if 'tcat_quality_report_url_html' in feature['properties'] else None,
            "bbox": {
                "minLng": feature['bbox'][0],
                "maxLng": feature['bbox'][2],
                "minLat": feature['bbox'][1],
                "maxLat": feature['bbox'][3]
            }
        }
        index_items.append(index_item)
    with open(output_path, 'w') as f:
        json.dump(index_items, f, separators=(',', ':'), ensure_ascii=False)




if __name__ == "__main__":
    main()
