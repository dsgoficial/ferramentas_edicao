<!DOCTYPE qgis PUBLIC 'http://mrcc.com/qgis.dtd' 'SYSTEM'>
<qgis styleCategories="Symbology|Labeling" version="3.24.3-Tisler" labelsEnabled="1">
  <renderer-v2 enableorderby="0" forceraster="0" type="mergedFeatureRenderer" symbollevels="0" referencescale="-1">
    <renderer-v2 enableorderby="0" forceraster="0" type="RuleRenderer" symbollevels="0" referencescale="-1">
      <rules key="{ff3995e7-5994-44a3-800a-da9a9d3e9d9f}">
        <rule label="A10418A" symbol="0" filter="tipo = 2 and sobreposto = 2 and visivel = 1" description="Terra indígena" key="{e3ff5477-3494-4155-a59d-e6a9b4e39ddc}"/>
        <rule label="A10418A sobreposto" symbol="1" filter="tipo = 2 and sobreposto = 1 and visivel = 1" description="Terra indígena" key="{4cb62d00-cb4e-430b-9e64-a271c5211c1c}"/>
        <rule label="A10420A" symbol="2" filter="tipo in (5,24,25,26,27,28,29,30,31,32,33,34,35) and sobreposto = 2 and visivel = 1" description="Unidade de conservação" key="{09f0728c-f622-4aea-b307-c2dd92512648}"/>
        <rule label="A10420A sobreposto" symbol="3" filter="tipo in (5,24,25,26,27,28,29,30,31,32,33,34,35) and sobreposto = 1 and visivel = 1" description="Unidade de conservação" key="{6f8527a2-61b5-4534-8c2f-b780432d5412}"/>
        <rule label="A10408A" symbol="4" filter="tipo = 36 and sobreposto = 2 and visivel = 1" description="Área militar" key="{1e2d5c72-25d9-463c-98b6-25688afbcd8e}"/>
        <rule label="A10408A sobreposto" symbol="5" filter="tipo = 36 and sobreposto = 1 and visivel = 1" description="Área militar" key="{66cc7f26-7596-4dfe-b3f1-e3939754c98a}"/>
        <rule label="Território quilombola" symbol="6" filter="tipo = 3 and sobreposto = 2 and visivel = 1" description="Território quilombola" key="{54268ecb-669a-40fe-bb3a-0abb43bf5505}"/>
        <rule label="Território quilombola sobreposto" symbol="7" filter="tipo = 3 and sobreposto = 1 and visivel = 1" description="Território quilombola" key="{d0d4cb85-97b1-451e-b32a-58e34216e04f}"/>
        <rule label="Assentamento rural" symbol="8" filter="tipo = 4 and sobreposto = 2 and visivel = 1" description="Assentamento rural" key="{3037a4b1-bb9d-48b3-a4b9-e58b335d73dd}"/>
        <rule label="Assentamento rural sobreposto" symbol="9" filter="tipo = 4 and sobreposto = 1 and visivel = 1" description="Assentamento rural" key="{22d28e39-ad43-4f3e-af3a-de90a9f4bb52}"/>
        <rule label="Não visível" symbol="10" filter="ELSE" key="{e5119071-ad0a-4681-a83e-72b601bec034}"/>
      </rules>
      <symbols>
        <symbol force_rhr="0" name="0" alpha="1" type="line" clip_to_extent="1">
          <data_defined_properties>
            <Option type="Map">
              <Option value="" name="name" type="QString"/>
              <Option name="properties"/>
              <Option value="collection" name="type" type="QString"/>
            </Option>
          </data_defined_properties>
          <layer enabled="1" locked="0" class="SimpleLine" pass="0">
            <Option type="Map">
              <Option value="0" name="align_dash_pattern" type="QString"/>
              <Option value="square" name="capstyle" type="QString"/>
              <Option value="5;2" name="customdash" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="customdash_map_unit_scale" type="QString"/>
              <Option value="MM" name="customdash_unit" type="QString"/>
              <Option value="0" name="dash_pattern_offset" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="dash_pattern_offset_map_unit_scale" type="QString"/>
              <Option value="MM" name="dash_pattern_offset_unit" type="QString"/>
              <Option value="0" name="draw_inside_polygon" type="QString"/>
              <Option value="bevel" name="joinstyle" type="QString"/>
              <Option value="201,201,201,255" name="line_color" type="QString"/>
              <Option value="solid" name="line_style" type="QString"/>
              <Option value="1" name="line_width" type="QString"/>
              <Option value="MM" name="line_width_unit" type="QString"/>
              <Option value="0" name="offset" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="offset_map_unit_scale" type="QString"/>
              <Option value="MM" name="offset_unit" type="QString"/>
              <Option value="0" name="ring_filter" type="QString"/>
              <Option value="0" name="trim_distance_end" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="trim_distance_end_map_unit_scale" type="QString"/>
              <Option value="MM" name="trim_distance_end_unit" type="QString"/>
              <Option value="0" name="trim_distance_start" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="trim_distance_start_map_unit_scale" type="QString"/>
              <Option value="MM" name="trim_distance_start_unit" type="QString"/>
              <Option value="0" name="tweak_dash_pattern_on_corners" type="QString"/>
              <Option value="0" name="use_custom_dash" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="width_map_unit_scale" type="QString"/>
            </Option>
            <prop v="0" k="align_dash_pattern"/>
            <prop v="square" k="capstyle"/>
            <prop v="5;2" k="customdash"/>
            <prop v="3x:0,0,0,0,0,0" k="customdash_map_unit_scale"/>
            <prop v="MM" k="customdash_unit"/>
            <prop v="0" k="dash_pattern_offset"/>
            <prop v="3x:0,0,0,0,0,0" k="dash_pattern_offset_map_unit_scale"/>
            <prop v="MM" k="dash_pattern_offset_unit"/>
            <prop v="0" k="draw_inside_polygon"/>
            <prop v="bevel" k="joinstyle"/>
            <prop v="201,201,201,255" k="line_color"/>
            <prop v="solid" k="line_style"/>
            <prop v="1" k="line_width"/>
            <prop v="MM" k="line_width_unit"/>
            <prop v="0" k="offset"/>
            <prop v="3x:0,0,0,0,0,0" k="offset_map_unit_scale"/>
            <prop v="MM" k="offset_unit"/>
            <prop v="0" k="ring_filter"/>
            <prop v="0" k="trim_distance_end"/>
            <prop v="3x:0,0,0,0,0,0" k="trim_distance_end_map_unit_scale"/>
            <prop v="MM" k="trim_distance_end_unit"/>
            <prop v="0" k="trim_distance_start"/>
            <prop v="3x:0,0,0,0,0,0" k="trim_distance_start_map_unit_scale"/>
            <prop v="MM" k="trim_distance_start_unit"/>
            <prop v="0" k="tweak_dash_pattern_on_corners"/>
            <prop v="0" k="use_custom_dash"/>
            <prop v="3x:0,0,0,0,0,0" k="width_map_unit_scale"/>
            <data_defined_properties>
              <Option type="Map">
                <Option value="" name="name" type="QString"/>
                <Option name="properties" type="Map">
                  <Option name="outlineColor" type="Map">
                    <Option value="true" name="active" type="bool"/>
                    <Option value="project_color('cinza-12_211-211-211_#D3D3D3')" name="expression" type="QString"/>
                    <Option value="3" name="type" type="int"/>
                  </Option>
                </Option>
                <Option value="collection" name="type" type="QString"/>
              </Option>
            </data_defined_properties>
          </layer>
          <layer enabled="1" locked="0" class="SimpleLine" pass="0">
            <Option type="Map">
              <Option value="0" name="align_dash_pattern" type="QString"/>
              <Option value="square" name="capstyle" type="QString"/>
              <Option value="3;2" name="customdash" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="customdash_map_unit_scale" type="QString"/>
              <Option value="MM" name="customdash_unit" type="QString"/>
              <Option value="0" name="dash_pattern_offset" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="dash_pattern_offset_map_unit_scale" type="QString"/>
              <Option value="MM" name="dash_pattern_offset_unit" type="QString"/>
              <Option value="0" name="draw_inside_polygon" type="QString"/>
              <Option value="bevel" name="joinstyle" type="QString"/>
              <Option value="131,194,164,255" name="line_color" type="QString"/>
              <Option value="solid" name="line_style" type="QString"/>
              <Option value="0.15" name="line_width" type="QString"/>
              <Option value="MM" name="line_width_unit" type="QString"/>
              <Option value="0" name="offset" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="offset_map_unit_scale" type="QString"/>
              <Option value="MM" name="offset_unit" type="QString"/>
              <Option value="0" name="ring_filter" type="QString"/>
              <Option value="0" name="trim_distance_end" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="trim_distance_end_map_unit_scale" type="QString"/>
              <Option value="MM" name="trim_distance_end_unit" type="QString"/>
              <Option value="0" name="trim_distance_start" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="trim_distance_start_map_unit_scale" type="QString"/>
              <Option value="MM" name="trim_distance_start_unit" type="QString"/>
              <Option value="0" name="tweak_dash_pattern_on_corners" type="QString"/>
              <Option value="1" name="use_custom_dash" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="width_map_unit_scale" type="QString"/>
            </Option>
            <prop v="0" k="align_dash_pattern"/>
            <prop v="square" k="capstyle"/>
            <prop v="3;2" k="customdash"/>
            <prop v="3x:0,0,0,0,0,0" k="customdash_map_unit_scale"/>
            <prop v="MM" k="customdash_unit"/>
            <prop v="0" k="dash_pattern_offset"/>
            <prop v="3x:0,0,0,0,0,0" k="dash_pattern_offset_map_unit_scale"/>
            <prop v="MM" k="dash_pattern_offset_unit"/>
            <prop v="0" k="draw_inside_polygon"/>
            <prop v="bevel" k="joinstyle"/>
            <prop v="131,194,164,255" k="line_color"/>
            <prop v="solid" k="line_style"/>
            <prop v="0.15" k="line_width"/>
            <prop v="MM" k="line_width_unit"/>
            <prop v="0" k="offset"/>
            <prop v="3x:0,0,0,0,0,0" k="offset_map_unit_scale"/>
            <prop v="MM" k="offset_unit"/>
            <prop v="0" k="ring_filter"/>
            <prop v="0" k="trim_distance_end"/>
            <prop v="3x:0,0,0,0,0,0" k="trim_distance_end_map_unit_scale"/>
            <prop v="MM" k="trim_distance_end_unit"/>
            <prop v="0" k="trim_distance_start"/>
            <prop v="3x:0,0,0,0,0,0" k="trim_distance_start_map_unit_scale"/>
            <prop v="MM" k="trim_distance_start_unit"/>
            <prop v="0" k="tweak_dash_pattern_on_corners"/>
            <prop v="1" k="use_custom_dash"/>
            <prop v="3x:0,0,0,0,0,0" k="width_map_unit_scale"/>
            <data_defined_properties>
              <Option type="Map">
                <Option value="" name="name" type="QString"/>
                <Option name="properties" type="Map">
                  <Option name="outlineColor" type="Map">
                    <Option value="true" name="active" type="bool"/>
                    <Option value="project_color('verde346-100_23-158-106_#179E6A')" name="expression" type="QString"/>
                    <Option value="3" name="type" type="int"/>
                  </Option>
                </Option>
                <Option value="collection" name="type" type="QString"/>
              </Option>
            </data_defined_properties>
          </layer>
          <layer enabled="1" locked="0" class="MarkerLine" pass="0">
            <Option type="Map">
              <Option value="4" name="average_angle_length" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="average_angle_map_unit_scale" type="QString"/>
              <Option value="MM" name="average_angle_unit" type="QString"/>
              <Option value="5" name="interval" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="interval_map_unit_scale" type="QString"/>
              <Option value="MM" name="interval_unit" type="QString"/>
              <Option value="0" name="offset" type="QString"/>
              <Option value="4" name="offset_along_line" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="offset_along_line_map_unit_scale" type="QString"/>
              <Option value="MM" name="offset_along_line_unit" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="offset_map_unit_scale" type="QString"/>
              <Option value="MM" name="offset_unit" type="QString"/>
              <Option value="true" name="place_on_every_part" type="bool"/>
              <Option value="Interval" name="placements" type="QString"/>
              <Option value="0" name="ring_filter" type="QString"/>
              <Option value="1" name="rotate" type="QString"/>
            </Option>
            <prop v="4" k="average_angle_length"/>
            <prop v="3x:0,0,0,0,0,0" k="average_angle_map_unit_scale"/>
            <prop v="MM" k="average_angle_unit"/>
            <prop v="5" k="interval"/>
            <prop v="3x:0,0,0,0,0,0" k="interval_map_unit_scale"/>
            <prop v="MM" k="interval_unit"/>
            <prop v="0" k="offset"/>
            <prop v="4" k="offset_along_line"/>
            <prop v="3x:0,0,0,0,0,0" k="offset_along_line_map_unit_scale"/>
            <prop v="MM" k="offset_along_line_unit"/>
            <prop v="3x:0,0,0,0,0,0" k="offset_map_unit_scale"/>
            <prop v="MM" k="offset_unit"/>
            <prop v="true" k="place_on_every_part"/>
            <prop v="Interval" k="placements"/>
            <prop v="0" k="ring_filter"/>
            <prop v="1" k="rotate"/>
            <data_defined_properties>
              <Option type="Map">
                <Option value="" name="name" type="QString"/>
                <Option name="properties"/>
                <Option value="collection" name="type" type="QString"/>
              </Option>
            </data_defined_properties>
            <symbol force_rhr="0" name="@0@2" alpha="1" type="marker" clip_to_extent="1">
              <data_defined_properties>
                <Option type="Map">
                  <Option value="" name="name" type="QString"/>
                  <Option name="properties"/>
                  <Option value="collection" name="type" type="QString"/>
                </Option>
              </data_defined_properties>
              <layer enabled="1" locked="0" class="SimpleMarker" pass="0">
                <Option type="Map">
                  <Option value="0" name="angle" type="QString"/>
                  <Option value="square" name="cap_style" type="QString"/>
                  <Option value="0,0,0,255" name="color" type="QString"/>
                  <Option value="1" name="horizontal_anchor_point" type="QString"/>
                  <Option value="bevel" name="joinstyle" type="QString"/>
                  <Option value="circle" name="name" type="QString"/>
                  <Option value="0,0" name="offset" type="QString"/>
                  <Option value="3x:0,0,0,0,0,0" name="offset_map_unit_scale" type="QString"/>
                  <Option value="MM" name="offset_unit" type="QString"/>
                  <Option value="35,35,35,255" name="outline_color" type="QString"/>
                  <Option value="no" name="outline_style" type="QString"/>
                  <Option value="0" name="outline_width" type="QString"/>
                  <Option value="3x:0,0,0,0,0,0" name="outline_width_map_unit_scale" type="QString"/>
                  <Option value="MM" name="outline_width_unit" type="QString"/>
                  <Option value="diameter" name="scale_method" type="QString"/>
                  <Option value="0.25" name="size" type="QString"/>
                  <Option value="3x:0,0,0,0,0,0" name="size_map_unit_scale" type="QString"/>
                  <Option value="MM" name="size_unit" type="QString"/>
                  <Option value="1" name="vertical_anchor_point" type="QString"/>
                </Option>
                <prop v="0" k="angle"/>
                <prop v="square" k="cap_style"/>
                <prop v="0,0,0,255" k="color"/>
                <prop v="1" k="horizontal_anchor_point"/>
                <prop v="bevel" k="joinstyle"/>
                <prop v="circle" k="name"/>
                <prop v="0,0" k="offset"/>
                <prop v="3x:0,0,0,0,0,0" k="offset_map_unit_scale"/>
                <prop v="MM" k="offset_unit"/>
                <prop v="35,35,35,255" k="outline_color"/>
                <prop v="no" k="outline_style"/>
                <prop v="0" k="outline_width"/>
                <prop v="3x:0,0,0,0,0,0" k="outline_width_map_unit_scale"/>
                <prop v="MM" k="outline_width_unit"/>
                <prop v="diameter" k="scale_method"/>
                <prop v="0.25" k="size"/>
                <prop v="3x:0,0,0,0,0,0" k="size_map_unit_scale"/>
                <prop v="MM" k="size_unit"/>
                <prop v="1" k="vertical_anchor_point"/>
                <data_defined_properties>
                  <Option type="Map">
                    <Option value="" name="name" type="QString"/>
                    <Option name="properties" type="Map">
                      <Option name="fillColor" type="Map">
                        <Option value="true" name="active" type="bool"/>
                        <Option value="project_color('verde346-100_23-158-106_#179E6A')" name="expression" type="QString"/>
                        <Option value="3" name="type" type="int"/>
                      </Option>
                      <Option name="outlineColor" type="Map">
                        <Option value="true" name="active" type="bool"/>
                        <Option value="project_color('verde346-100_23-158-106_#179E6A')" name="expression" type="QString"/>
                        <Option value="3" name="type" type="int"/>
                      </Option>
                    </Option>
                    <Option value="collection" name="type" type="QString"/>
                  </Option>
                </data_defined_properties>
              </layer>
            </symbol>
          </layer>
        </symbol>
        <symbol force_rhr="0" name="1" alpha="1" type="line" clip_to_extent="1">
          <data_defined_properties>
            <Option type="Map">
              <Option value="" name="name" type="QString"/>
              <Option name="properties"/>
              <Option value="collection" name="type" type="QString"/>
            </Option>
          </data_defined_properties>
          <layer enabled="1" locked="0" class="SimpleLine" pass="0">
            <Option type="Map">
              <Option value="0" name="align_dash_pattern" type="QString"/>
              <Option value="square" name="capstyle" type="QString"/>
              <Option value="5;10" name="customdash" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="customdash_map_unit_scale" type="QString"/>
              <Option value="MM" name="customdash_unit" type="QString"/>
              <Option value="0" name="dash_pattern_offset" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="dash_pattern_offset_map_unit_scale" type="QString"/>
              <Option value="MM" name="dash_pattern_offset_unit" type="QString"/>
              <Option value="0" name="draw_inside_polygon" type="QString"/>
              <Option value="bevel" name="joinstyle" type="QString"/>
              <Option value="201,201,201,255" name="line_color" type="QString"/>
              <Option value="solid" name="line_style" type="QString"/>
              <Option value="1" name="line_width" type="QString"/>
              <Option value="MM" name="line_width_unit" type="QString"/>
              <Option value="0" name="offset" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="offset_map_unit_scale" type="QString"/>
              <Option value="MM" name="offset_unit" type="QString"/>
              <Option value="0" name="ring_filter" type="QString"/>
              <Option value="0" name="trim_distance_end" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="trim_distance_end_map_unit_scale" type="QString"/>
              <Option value="MM" name="trim_distance_end_unit" type="QString"/>
              <Option value="0" name="trim_distance_start" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="trim_distance_start_map_unit_scale" type="QString"/>
              <Option value="MM" name="trim_distance_start_unit" type="QString"/>
              <Option value="0" name="tweak_dash_pattern_on_corners" type="QString"/>
              <Option value="1" name="use_custom_dash" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="width_map_unit_scale" type="QString"/>
            </Option>
            <prop v="0" k="align_dash_pattern"/>
            <prop v="square" k="capstyle"/>
            <prop v="5;10" k="customdash"/>
            <prop v="3x:0,0,0,0,0,0" k="customdash_map_unit_scale"/>
            <prop v="MM" k="customdash_unit"/>
            <prop v="0" k="dash_pattern_offset"/>
            <prop v="3x:0,0,0,0,0,0" k="dash_pattern_offset_map_unit_scale"/>
            <prop v="MM" k="dash_pattern_offset_unit"/>
            <prop v="0" k="draw_inside_polygon"/>
            <prop v="bevel" k="joinstyle"/>
            <prop v="201,201,201,255" k="line_color"/>
            <prop v="solid" k="line_style"/>
            <prop v="1" k="line_width"/>
            <prop v="MM" k="line_width_unit"/>
            <prop v="0" k="offset"/>
            <prop v="3x:0,0,0,0,0,0" k="offset_map_unit_scale"/>
            <prop v="MM" k="offset_unit"/>
            <prop v="0" k="ring_filter"/>
            <prop v="0" k="trim_distance_end"/>
            <prop v="3x:0,0,0,0,0,0" k="trim_distance_end_map_unit_scale"/>
            <prop v="MM" k="trim_distance_end_unit"/>
            <prop v="0" k="trim_distance_start"/>
            <prop v="3x:0,0,0,0,0,0" k="trim_distance_start_map_unit_scale"/>
            <prop v="MM" k="trim_distance_start_unit"/>
            <prop v="0" k="tweak_dash_pattern_on_corners"/>
            <prop v="1" k="use_custom_dash"/>
            <prop v="3x:0,0,0,0,0,0" k="width_map_unit_scale"/>
            <data_defined_properties>
              <Option type="Map">
                <Option value="" name="name" type="QString"/>
                <Option name="properties" type="Map">
                  <Option name="outlineColor" type="Map">
                    <Option value="true" name="active" type="bool"/>
                    <Option value="project_color('cinza-12_211-211-211_#D3D3D3')" name="expression" type="QString"/>
                    <Option value="3" name="type" type="int"/>
                  </Option>
                </Option>
                <Option value="collection" name="type" type="QString"/>
              </Option>
            </data_defined_properties>
          </layer>
          <layer enabled="1" locked="0" class="SimpleLine" pass="0">
            <Option type="Map">
              <Option value="0" name="align_dash_pattern" type="QString"/>
              <Option value="square" name="capstyle" type="QString"/>
              <Option value="3;12" name="customdash" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="customdash_map_unit_scale" type="QString"/>
              <Option value="MM" name="customdash_unit" type="QString"/>
              <Option value="0" name="dash_pattern_offset" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="dash_pattern_offset_map_unit_scale" type="QString"/>
              <Option value="MM" name="dash_pattern_offset_unit" type="QString"/>
              <Option value="0" name="draw_inside_polygon" type="QString"/>
              <Option value="bevel" name="joinstyle" type="QString"/>
              <Option value="131,194,164,255" name="line_color" type="QString"/>
              <Option value="solid" name="line_style" type="QString"/>
              <Option value="0.15" name="line_width" type="QString"/>
              <Option value="MM" name="line_width_unit" type="QString"/>
              <Option value="0" name="offset" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="offset_map_unit_scale" type="QString"/>
              <Option value="MM" name="offset_unit" type="QString"/>
              <Option value="0" name="ring_filter" type="QString"/>
              <Option value="0" name="trim_distance_end" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="trim_distance_end_map_unit_scale" type="QString"/>
              <Option value="MM" name="trim_distance_end_unit" type="QString"/>
              <Option value="0" name="trim_distance_start" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="trim_distance_start_map_unit_scale" type="QString"/>
              <Option value="MM" name="trim_distance_start_unit" type="QString"/>
              <Option value="0" name="tweak_dash_pattern_on_corners" type="QString"/>
              <Option value="1" name="use_custom_dash" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="width_map_unit_scale" type="QString"/>
            </Option>
            <prop v="0" k="align_dash_pattern"/>
            <prop v="square" k="capstyle"/>
            <prop v="3;12" k="customdash"/>
            <prop v="3x:0,0,0,0,0,0" k="customdash_map_unit_scale"/>
            <prop v="MM" k="customdash_unit"/>
            <prop v="0" k="dash_pattern_offset"/>
            <prop v="3x:0,0,0,0,0,0" k="dash_pattern_offset_map_unit_scale"/>
            <prop v="MM" k="dash_pattern_offset_unit"/>
            <prop v="0" k="draw_inside_polygon"/>
            <prop v="bevel" k="joinstyle"/>
            <prop v="131,194,164,255" k="line_color"/>
            <prop v="solid" k="line_style"/>
            <prop v="0.15" k="line_width"/>
            <prop v="MM" k="line_width_unit"/>
            <prop v="0" k="offset"/>
            <prop v="3x:0,0,0,0,0,0" k="offset_map_unit_scale"/>
            <prop v="MM" k="offset_unit"/>
            <prop v="0" k="ring_filter"/>
            <prop v="0" k="trim_distance_end"/>
            <prop v="3x:0,0,0,0,0,0" k="trim_distance_end_map_unit_scale"/>
            <prop v="MM" k="trim_distance_end_unit"/>
            <prop v="0" k="trim_distance_start"/>
            <prop v="3x:0,0,0,0,0,0" k="trim_distance_start_map_unit_scale"/>
            <prop v="MM" k="trim_distance_start_unit"/>
            <prop v="0" k="tweak_dash_pattern_on_corners"/>
            <prop v="1" k="use_custom_dash"/>
            <prop v="3x:0,0,0,0,0,0" k="width_map_unit_scale"/>
            <data_defined_properties>
              <Option type="Map">
                <Option value="" name="name" type="QString"/>
                <Option name="properties" type="Map">
                  <Option name="outlineColor" type="Map">
                    <Option value="true" name="active" type="bool"/>
                    <Option value="project_color('verde346-100_23-158-106_#179E6A')" name="expression" type="QString"/>
                    <Option value="3" name="type" type="int"/>
                  </Option>
                </Option>
                <Option value="collection" name="type" type="QString"/>
              </Option>
            </data_defined_properties>
          </layer>
          <layer enabled="1" locked="0" class="MarkerLine" pass="0">
            <Option type="Map">
              <Option value="4" name="average_angle_length" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="average_angle_map_unit_scale" type="QString"/>
              <Option value="MM" name="average_angle_unit" type="QString"/>
              <Option value="15" name="interval" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="interval_map_unit_scale" type="QString"/>
              <Option value="MM" name="interval_unit" type="QString"/>
              <Option value="0" name="offset" type="QString"/>
              <Option value="4" name="offset_along_line" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="offset_along_line_map_unit_scale" type="QString"/>
              <Option value="MM" name="offset_along_line_unit" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="offset_map_unit_scale" type="QString"/>
              <Option value="MM" name="offset_unit" type="QString"/>
              <Option value="true" name="place_on_every_part" type="bool"/>
              <Option value="Interval" name="placements" type="QString"/>
              <Option value="0" name="ring_filter" type="QString"/>
              <Option value="1" name="rotate" type="QString"/>
            </Option>
            <prop v="4" k="average_angle_length"/>
            <prop v="3x:0,0,0,0,0,0" k="average_angle_map_unit_scale"/>
            <prop v="MM" k="average_angle_unit"/>
            <prop v="15" k="interval"/>
            <prop v="3x:0,0,0,0,0,0" k="interval_map_unit_scale"/>
            <prop v="MM" k="interval_unit"/>
            <prop v="0" k="offset"/>
            <prop v="4" k="offset_along_line"/>
            <prop v="3x:0,0,0,0,0,0" k="offset_along_line_map_unit_scale"/>
            <prop v="MM" k="offset_along_line_unit"/>
            <prop v="3x:0,0,0,0,0,0" k="offset_map_unit_scale"/>
            <prop v="MM" k="offset_unit"/>
            <prop v="true" k="place_on_every_part"/>
            <prop v="Interval" k="placements"/>
            <prop v="0" k="ring_filter"/>
            <prop v="1" k="rotate"/>
            <data_defined_properties>
              <Option type="Map">
                <Option value="" name="name" type="QString"/>
                <Option name="properties"/>
                <Option value="collection" name="type" type="QString"/>
              </Option>
            </data_defined_properties>
            <symbol force_rhr="0" name="@1@2" alpha="1" type="marker" clip_to_extent="1">
              <data_defined_properties>
                <Option type="Map">
                  <Option value="" name="name" type="QString"/>
                  <Option name="properties"/>
                  <Option value="collection" name="type" type="QString"/>
                </Option>
              </data_defined_properties>
              <layer enabled="1" locked="0" class="SimpleMarker" pass="0">
                <Option type="Map">
                  <Option value="0" name="angle" type="QString"/>
                  <Option value="square" name="cap_style" type="QString"/>
                  <Option value="0,0,0,255" name="color" type="QString"/>
                  <Option value="1" name="horizontal_anchor_point" type="QString"/>
                  <Option value="bevel" name="joinstyle" type="QString"/>
                  <Option value="circle" name="name" type="QString"/>
                  <Option value="0,0" name="offset" type="QString"/>
                  <Option value="3x:0,0,0,0,0,0" name="offset_map_unit_scale" type="QString"/>
                  <Option value="MM" name="offset_unit" type="QString"/>
                  <Option value="35,35,35,255" name="outline_color" type="QString"/>
                  <Option value="no" name="outline_style" type="QString"/>
                  <Option value="0" name="outline_width" type="QString"/>
                  <Option value="3x:0,0,0,0,0,0" name="outline_width_map_unit_scale" type="QString"/>
                  <Option value="MM" name="outline_width_unit" type="QString"/>
                  <Option value="diameter" name="scale_method" type="QString"/>
                  <Option value="0.25" name="size" type="QString"/>
                  <Option value="3x:0,0,0,0,0,0" name="size_map_unit_scale" type="QString"/>
                  <Option value="MM" name="size_unit" type="QString"/>
                  <Option value="1" name="vertical_anchor_point" type="QString"/>
                </Option>
                <prop v="0" k="angle"/>
                <prop v="square" k="cap_style"/>
                <prop v="0,0,0,255" k="color"/>
                <prop v="1" k="horizontal_anchor_point"/>
                <prop v="bevel" k="joinstyle"/>
                <prop v="circle" k="name"/>
                <prop v="0,0" k="offset"/>
                <prop v="3x:0,0,0,0,0,0" k="offset_map_unit_scale"/>
                <prop v="MM" k="offset_unit"/>
                <prop v="35,35,35,255" k="outline_color"/>
                <prop v="no" k="outline_style"/>
                <prop v="0" k="outline_width"/>
                <prop v="3x:0,0,0,0,0,0" k="outline_width_map_unit_scale"/>
                <prop v="MM" k="outline_width_unit"/>
                <prop v="diameter" k="scale_method"/>
                <prop v="0.25" k="size"/>
                <prop v="3x:0,0,0,0,0,0" k="size_map_unit_scale"/>
                <prop v="MM" k="size_unit"/>
                <prop v="1" k="vertical_anchor_point"/>
                <data_defined_properties>
                  <Option type="Map">
                    <Option value="" name="name" type="QString"/>
                    <Option name="properties" type="Map">
                      <Option name="fillColor" type="Map">
                        <Option value="true" name="active" type="bool"/>
                        <Option value="project_color('verde346-100_23-158-106_#179E6A')" name="expression" type="QString"/>
                        <Option value="3" name="type" type="int"/>
                      </Option>
                      <Option name="outlineColor" type="Map">
                        <Option value="true" name="active" type="bool"/>
                        <Option value="project_color('verde346-100_23-158-106_#179E6A')" name="expression" type="QString"/>
                        <Option value="3" name="type" type="int"/>
                      </Option>
                    </Option>
                    <Option value="collection" name="type" type="QString"/>
                  </Option>
                </data_defined_properties>
              </layer>
            </symbol>
          </layer>
        </symbol>
        <symbol force_rhr="0" name="2" alpha="1" type="line" clip_to_extent="1">
          <data_defined_properties>
            <Option type="Map">
              <Option value="" name="name" type="QString"/>
              <Option name="properties"/>
              <Option value="collection" name="type" type="QString"/>
            </Option>
          </data_defined_properties>
          <layer enabled="1" locked="0" class="SimpleLine" pass="0">
            <Option type="Map">
              <Option value="0" name="align_dash_pattern" type="QString"/>
              <Option value="square" name="capstyle" type="QString"/>
              <Option value="5;2" name="customdash" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="customdash_map_unit_scale" type="QString"/>
              <Option value="MM" name="customdash_unit" type="QString"/>
              <Option value="0" name="dash_pattern_offset" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="dash_pattern_offset_map_unit_scale" type="QString"/>
              <Option value="MM" name="dash_pattern_offset_unit" type="QString"/>
              <Option value="0" name="draw_inside_polygon" type="QString"/>
              <Option value="bevel" name="joinstyle" type="QString"/>
              <Option value="131,194,164,255" name="line_color" type="QString"/>
              <Option value="solid" name="line_style" type="QString"/>
              <Option value="1" name="line_width" type="QString"/>
              <Option value="MM" name="line_width_unit" type="QString"/>
              <Option value="0" name="offset" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="offset_map_unit_scale" type="QString"/>
              <Option value="MM" name="offset_unit" type="QString"/>
              <Option value="0" name="ring_filter" type="QString"/>
              <Option value="0" name="trim_distance_end" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="trim_distance_end_map_unit_scale" type="QString"/>
              <Option value="MM" name="trim_distance_end_unit" type="QString"/>
              <Option value="0" name="trim_distance_start" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="trim_distance_start_map_unit_scale" type="QString"/>
              <Option value="MM" name="trim_distance_start_unit" type="QString"/>
              <Option value="0" name="tweak_dash_pattern_on_corners" type="QString"/>
              <Option value="0" name="use_custom_dash" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="width_map_unit_scale" type="QString"/>
            </Option>
            <prop v="0" k="align_dash_pattern"/>
            <prop v="square" k="capstyle"/>
            <prop v="5;2" k="customdash"/>
            <prop v="3x:0,0,0,0,0,0" k="customdash_map_unit_scale"/>
            <prop v="MM" k="customdash_unit"/>
            <prop v="0" k="dash_pattern_offset"/>
            <prop v="3x:0,0,0,0,0,0" k="dash_pattern_offset_map_unit_scale"/>
            <prop v="MM" k="dash_pattern_offset_unit"/>
            <prop v="0" k="draw_inside_polygon"/>
            <prop v="bevel" k="joinstyle"/>
            <prop v="131,194,164,255" k="line_color"/>
            <prop v="solid" k="line_style"/>
            <prop v="1" k="line_width"/>
            <prop v="MM" k="line_width_unit"/>
            <prop v="0" k="offset"/>
            <prop v="3x:0,0,0,0,0,0" k="offset_map_unit_scale"/>
            <prop v="MM" k="offset_unit"/>
            <prop v="0" k="ring_filter"/>
            <prop v="0" k="trim_distance_end"/>
            <prop v="3x:0,0,0,0,0,0" k="trim_distance_end_map_unit_scale"/>
            <prop v="MM" k="trim_distance_end_unit"/>
            <prop v="0" k="trim_distance_start"/>
            <prop v="3x:0,0,0,0,0,0" k="trim_distance_start_map_unit_scale"/>
            <prop v="MM" k="trim_distance_start_unit"/>
            <prop v="0" k="tweak_dash_pattern_on_corners"/>
            <prop v="0" k="use_custom_dash"/>
            <prop v="3x:0,0,0,0,0,0" k="width_map_unit_scale"/>
            <data_defined_properties>
              <Option type="Map">
                <Option value="" name="name" type="QString"/>
                <Option name="properties" type="Map">
                  <Option name="outlineColor" type="Map">
                    <Option value="true" name="active" type="bool"/>
                    <Option value="project_color('verde346-42_131-194-164_#83C2A4')" name="expression" type="QString"/>
                    <Option value="3" name="type" type="int"/>
                  </Option>
                </Option>
                <Option value="collection" name="type" type="QString"/>
              </Option>
            </data_defined_properties>
          </layer>
          <layer enabled="1" locked="0" class="SimpleLine" pass="0">
            <Option type="Map">
              <Option value="0" name="align_dash_pattern" type="QString"/>
              <Option value="square" name="capstyle" type="QString"/>
              <Option value="3;2" name="customdash" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="customdash_map_unit_scale" type="QString"/>
              <Option value="MM" name="customdash_unit" type="QString"/>
              <Option value="0" name="dash_pattern_offset" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="dash_pattern_offset_map_unit_scale" type="QString"/>
              <Option value="MM" name="dash_pattern_offset_unit" type="QString"/>
              <Option value="0" name="draw_inside_polygon" type="QString"/>
              <Option value="bevel" name="joinstyle" type="QString"/>
              <Option value="0,0,0,255" name="line_color" type="QString"/>
              <Option value="solid" name="line_style" type="QString"/>
              <Option value="0.15" name="line_width" type="QString"/>
              <Option value="MM" name="line_width_unit" type="QString"/>
              <Option value="0" name="offset" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="offset_map_unit_scale" type="QString"/>
              <Option value="MM" name="offset_unit" type="QString"/>
              <Option value="0" name="ring_filter" type="QString"/>
              <Option value="0" name="trim_distance_end" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="trim_distance_end_map_unit_scale" type="QString"/>
              <Option value="MM" name="trim_distance_end_unit" type="QString"/>
              <Option value="0" name="trim_distance_start" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="trim_distance_start_map_unit_scale" type="QString"/>
              <Option value="MM" name="trim_distance_start_unit" type="QString"/>
              <Option value="0" name="tweak_dash_pattern_on_corners" type="QString"/>
              <Option value="1" name="use_custom_dash" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="width_map_unit_scale" type="QString"/>
            </Option>
            <prop v="0" k="align_dash_pattern"/>
            <prop v="square" k="capstyle"/>
            <prop v="3;2" k="customdash"/>
            <prop v="3x:0,0,0,0,0,0" k="customdash_map_unit_scale"/>
            <prop v="MM" k="customdash_unit"/>
            <prop v="0" k="dash_pattern_offset"/>
            <prop v="3x:0,0,0,0,0,0" k="dash_pattern_offset_map_unit_scale"/>
            <prop v="MM" k="dash_pattern_offset_unit"/>
            <prop v="0" k="draw_inside_polygon"/>
            <prop v="bevel" k="joinstyle"/>
            <prop v="0,0,0,255" k="line_color"/>
            <prop v="solid" k="line_style"/>
            <prop v="0.15" k="line_width"/>
            <prop v="MM" k="line_width_unit"/>
            <prop v="0" k="offset"/>
            <prop v="3x:0,0,0,0,0,0" k="offset_map_unit_scale"/>
            <prop v="MM" k="offset_unit"/>
            <prop v="0" k="ring_filter"/>
            <prop v="0" k="trim_distance_end"/>
            <prop v="3x:0,0,0,0,0,0" k="trim_distance_end_map_unit_scale"/>
            <prop v="MM" k="trim_distance_end_unit"/>
            <prop v="0" k="trim_distance_start"/>
            <prop v="3x:0,0,0,0,0,0" k="trim_distance_start_map_unit_scale"/>
            <prop v="MM" k="trim_distance_start_unit"/>
            <prop v="0" k="tweak_dash_pattern_on_corners"/>
            <prop v="1" k="use_custom_dash"/>
            <prop v="3x:0,0,0,0,0,0" k="width_map_unit_scale"/>
            <data_defined_properties>
              <Option type="Map">
                <Option value="" name="name" type="QString"/>
                <Option name="properties" type="Map">
                  <Option name="outlineColor" type="Map">
                    <Option value="true" name="active" type="bool"/>
                    <Option value="project_color('preto-0_0-0-0_#000000')" name="expression" type="QString"/>
                    <Option value="3" name="type" type="int"/>
                  </Option>
                </Option>
                <Option value="collection" name="type" type="QString"/>
              </Option>
            </data_defined_properties>
          </layer>
          <layer enabled="1" locked="0" class="MarkerLine" pass="0">
            <Option type="Map">
              <Option value="4" name="average_angle_length" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="average_angle_map_unit_scale" type="QString"/>
              <Option value="MM" name="average_angle_unit" type="QString"/>
              <Option value="5" name="interval" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="interval_map_unit_scale" type="QString"/>
              <Option value="MM" name="interval_unit" type="QString"/>
              <Option value="0" name="offset" type="QString"/>
              <Option value="4" name="offset_along_line" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="offset_along_line_map_unit_scale" type="QString"/>
              <Option value="MM" name="offset_along_line_unit" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="offset_map_unit_scale" type="QString"/>
              <Option value="MM" name="offset_unit" type="QString"/>
              <Option value="true" name="place_on_every_part" type="bool"/>
              <Option value="Interval" name="placements" type="QString"/>
              <Option value="0" name="ring_filter" type="QString"/>
              <Option value="1" name="rotate" type="QString"/>
            </Option>
            <prop v="4" k="average_angle_length"/>
            <prop v="3x:0,0,0,0,0,0" k="average_angle_map_unit_scale"/>
            <prop v="MM" k="average_angle_unit"/>
            <prop v="5" k="interval"/>
            <prop v="3x:0,0,0,0,0,0" k="interval_map_unit_scale"/>
            <prop v="MM" k="interval_unit"/>
            <prop v="0" k="offset"/>
            <prop v="4" k="offset_along_line"/>
            <prop v="3x:0,0,0,0,0,0" k="offset_along_line_map_unit_scale"/>
            <prop v="MM" k="offset_along_line_unit"/>
            <prop v="3x:0,0,0,0,0,0" k="offset_map_unit_scale"/>
            <prop v="MM" k="offset_unit"/>
            <prop v="true" k="place_on_every_part"/>
            <prop v="Interval" k="placements"/>
            <prop v="0" k="ring_filter"/>
            <prop v="1" k="rotate"/>
            <data_defined_properties>
              <Option type="Map">
                <Option value="" name="name" type="QString"/>
                <Option name="properties"/>
                <Option value="collection" name="type" type="QString"/>
              </Option>
            </data_defined_properties>
            <symbol force_rhr="0" name="@2@2" alpha="1" type="marker" clip_to_extent="1">
              <data_defined_properties>
                <Option type="Map">
                  <Option value="" name="name" type="QString"/>
                  <Option name="properties"/>
                  <Option value="collection" name="type" type="QString"/>
                </Option>
              </data_defined_properties>
              <layer enabled="1" locked="0" class="SimpleMarker" pass="0">
                <Option type="Map">
                  <Option value="0" name="angle" type="QString"/>
                  <Option value="square" name="cap_style" type="QString"/>
                  <Option value="0,0,0,255" name="color" type="QString"/>
                  <Option value="1" name="horizontal_anchor_point" type="QString"/>
                  <Option value="bevel" name="joinstyle" type="QString"/>
                  <Option value="circle" name="name" type="QString"/>
                  <Option value="0,0" name="offset" type="QString"/>
                  <Option value="3x:0,0,0,0,0,0" name="offset_map_unit_scale" type="QString"/>
                  <Option value="MM" name="offset_unit" type="QString"/>
                  <Option value="35,35,35,255" name="outline_color" type="QString"/>
                  <Option value="no" name="outline_style" type="QString"/>
                  <Option value="0" name="outline_width" type="QString"/>
                  <Option value="3x:0,0,0,0,0,0" name="outline_width_map_unit_scale" type="QString"/>
                  <Option value="MM" name="outline_width_unit" type="QString"/>
                  <Option value="diameter" name="scale_method" type="QString"/>
                  <Option value="0.25" name="size" type="QString"/>
                  <Option value="3x:0,0,0,0,0,0" name="size_map_unit_scale" type="QString"/>
                  <Option value="MM" name="size_unit" type="QString"/>
                  <Option value="1" name="vertical_anchor_point" type="QString"/>
                </Option>
                <prop v="0" k="angle"/>
                <prop v="square" k="cap_style"/>
                <prop v="0,0,0,255" k="color"/>
                <prop v="1" k="horizontal_anchor_point"/>
                <prop v="bevel" k="joinstyle"/>
                <prop v="circle" k="name"/>
                <prop v="0,0" k="offset"/>
                <prop v="3x:0,0,0,0,0,0" k="offset_map_unit_scale"/>
                <prop v="MM" k="offset_unit"/>
                <prop v="35,35,35,255" k="outline_color"/>
                <prop v="no" k="outline_style"/>
                <prop v="0" k="outline_width"/>
                <prop v="3x:0,0,0,0,0,0" k="outline_width_map_unit_scale"/>
                <prop v="MM" k="outline_width_unit"/>
                <prop v="diameter" k="scale_method"/>
                <prop v="0.25" k="size"/>
                <prop v="3x:0,0,0,0,0,0" k="size_map_unit_scale"/>
                <prop v="MM" k="size_unit"/>
                <prop v="1" k="vertical_anchor_point"/>
                <data_defined_properties>
                  <Option type="Map">
                    <Option value="" name="name" type="QString"/>
                    <Option name="properties" type="Map">
                      <Option name="fillColor" type="Map">
                        <Option value="true" name="active" type="bool"/>
                        <Option value="project_color('preto-0_0-0-0_#000000')" name="expression" type="QString"/>
                        <Option value="3" name="type" type="int"/>
                      </Option>
                      <Option name="outlineColor" type="Map">
                        <Option value="true" name="active" type="bool"/>
                        <Option value="project_color('preto-0_0-0-0_#000000')" name="expression" type="QString"/>
                        <Option value="3" name="type" type="int"/>
                      </Option>
                    </Option>
                    <Option value="collection" name="type" type="QString"/>
                  </Option>
                </data_defined_properties>
              </layer>
            </symbol>
          </layer>
        </symbol>
        <symbol force_rhr="0" name="3" alpha="1" type="line" clip_to_extent="1">
          <data_defined_properties>
            <Option type="Map">
              <Option value="" name="name" type="QString"/>
              <Option name="properties"/>
              <Option value="collection" name="type" type="QString"/>
            </Option>
          </data_defined_properties>
          <layer enabled="1" locked="0" class="SimpleLine" pass="0">
            <Option type="Map">
              <Option value="0" name="align_dash_pattern" type="QString"/>
              <Option value="square" name="capstyle" type="QString"/>
              <Option value="5;10" name="customdash" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="customdash_map_unit_scale" type="QString"/>
              <Option value="MM" name="customdash_unit" type="QString"/>
              <Option value="0" name="dash_pattern_offset" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="dash_pattern_offset_map_unit_scale" type="QString"/>
              <Option value="MM" name="dash_pattern_offset_unit" type="QString"/>
              <Option value="0" name="draw_inside_polygon" type="QString"/>
              <Option value="bevel" name="joinstyle" type="QString"/>
              <Option value="131,194,164,255" name="line_color" type="QString"/>
              <Option value="solid" name="line_style" type="QString"/>
              <Option value="1" name="line_width" type="QString"/>
              <Option value="MM" name="line_width_unit" type="QString"/>
              <Option value="0" name="offset" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="offset_map_unit_scale" type="QString"/>
              <Option value="MM" name="offset_unit" type="QString"/>
              <Option value="0" name="ring_filter" type="QString"/>
              <Option value="0" name="trim_distance_end" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="trim_distance_end_map_unit_scale" type="QString"/>
              <Option value="MM" name="trim_distance_end_unit" type="QString"/>
              <Option value="0" name="trim_distance_start" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="trim_distance_start_map_unit_scale" type="QString"/>
              <Option value="MM" name="trim_distance_start_unit" type="QString"/>
              <Option value="0" name="tweak_dash_pattern_on_corners" type="QString"/>
              <Option value="1" name="use_custom_dash" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="width_map_unit_scale" type="QString"/>
            </Option>
            <prop v="0" k="align_dash_pattern"/>
            <prop v="square" k="capstyle"/>
            <prop v="5;10" k="customdash"/>
            <prop v="3x:0,0,0,0,0,0" k="customdash_map_unit_scale"/>
            <prop v="MM" k="customdash_unit"/>
            <prop v="0" k="dash_pattern_offset"/>
            <prop v="3x:0,0,0,0,0,0" k="dash_pattern_offset_map_unit_scale"/>
            <prop v="MM" k="dash_pattern_offset_unit"/>
            <prop v="0" k="draw_inside_polygon"/>
            <prop v="bevel" k="joinstyle"/>
            <prop v="131,194,164,255" k="line_color"/>
            <prop v="solid" k="line_style"/>
            <prop v="1" k="line_width"/>
            <prop v="MM" k="line_width_unit"/>
            <prop v="0" k="offset"/>
            <prop v="3x:0,0,0,0,0,0" k="offset_map_unit_scale"/>
            <prop v="MM" k="offset_unit"/>
            <prop v="0" k="ring_filter"/>
            <prop v="0" k="trim_distance_end"/>
            <prop v="3x:0,0,0,0,0,0" k="trim_distance_end_map_unit_scale"/>
            <prop v="MM" k="trim_distance_end_unit"/>
            <prop v="0" k="trim_distance_start"/>
            <prop v="3x:0,0,0,0,0,0" k="trim_distance_start_map_unit_scale"/>
            <prop v="MM" k="trim_distance_start_unit"/>
            <prop v="0" k="tweak_dash_pattern_on_corners"/>
            <prop v="1" k="use_custom_dash"/>
            <prop v="3x:0,0,0,0,0,0" k="width_map_unit_scale"/>
            <data_defined_properties>
              <Option type="Map">
                <Option value="" name="name" type="QString"/>
                <Option name="properties" type="Map">
                  <Option name="outlineColor" type="Map">
                    <Option value="true" name="active" type="bool"/>
                    <Option value="project_color('verde346-42_131-194-164_#83C2A4')" name="expression" type="QString"/>
                    <Option value="3" name="type" type="int"/>
                  </Option>
                </Option>
                <Option value="collection" name="type" type="QString"/>
              </Option>
            </data_defined_properties>
          </layer>
          <layer enabled="1" locked="0" class="SimpleLine" pass="0">
            <Option type="Map">
              <Option value="0" name="align_dash_pattern" type="QString"/>
              <Option value="square" name="capstyle" type="QString"/>
              <Option value="3;12" name="customdash" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="customdash_map_unit_scale" type="QString"/>
              <Option value="MM" name="customdash_unit" type="QString"/>
              <Option value="0" name="dash_pattern_offset" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="dash_pattern_offset_map_unit_scale" type="QString"/>
              <Option value="MM" name="dash_pattern_offset_unit" type="QString"/>
              <Option value="0" name="draw_inside_polygon" type="QString"/>
              <Option value="bevel" name="joinstyle" type="QString"/>
              <Option value="0,0,0,255" name="line_color" type="QString"/>
              <Option value="solid" name="line_style" type="QString"/>
              <Option value="0.15" name="line_width" type="QString"/>
              <Option value="MM" name="line_width_unit" type="QString"/>
              <Option value="0" name="offset" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="offset_map_unit_scale" type="QString"/>
              <Option value="MM" name="offset_unit" type="QString"/>
              <Option value="0" name="ring_filter" type="QString"/>
              <Option value="0" name="trim_distance_end" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="trim_distance_end_map_unit_scale" type="QString"/>
              <Option value="MM" name="trim_distance_end_unit" type="QString"/>
              <Option value="0" name="trim_distance_start" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="trim_distance_start_map_unit_scale" type="QString"/>
              <Option value="MM" name="trim_distance_start_unit" type="QString"/>
              <Option value="0" name="tweak_dash_pattern_on_corners" type="QString"/>
              <Option value="1" name="use_custom_dash" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="width_map_unit_scale" type="QString"/>
            </Option>
            <prop v="0" k="align_dash_pattern"/>
            <prop v="square" k="capstyle"/>
            <prop v="3;12" k="customdash"/>
            <prop v="3x:0,0,0,0,0,0" k="customdash_map_unit_scale"/>
            <prop v="MM" k="customdash_unit"/>
            <prop v="0" k="dash_pattern_offset"/>
            <prop v="3x:0,0,0,0,0,0" k="dash_pattern_offset_map_unit_scale"/>
            <prop v="MM" k="dash_pattern_offset_unit"/>
            <prop v="0" k="draw_inside_polygon"/>
            <prop v="bevel" k="joinstyle"/>
            <prop v="0,0,0,255" k="line_color"/>
            <prop v="solid" k="line_style"/>
            <prop v="0.15" k="line_width"/>
            <prop v="MM" k="line_width_unit"/>
            <prop v="0" k="offset"/>
            <prop v="3x:0,0,0,0,0,0" k="offset_map_unit_scale"/>
            <prop v="MM" k="offset_unit"/>
            <prop v="0" k="ring_filter"/>
            <prop v="0" k="trim_distance_end"/>
            <prop v="3x:0,0,0,0,0,0" k="trim_distance_end_map_unit_scale"/>
            <prop v="MM" k="trim_distance_end_unit"/>
            <prop v="0" k="trim_distance_start"/>
            <prop v="3x:0,0,0,0,0,0" k="trim_distance_start_map_unit_scale"/>
            <prop v="MM" k="trim_distance_start_unit"/>
            <prop v="0" k="tweak_dash_pattern_on_corners"/>
            <prop v="1" k="use_custom_dash"/>
            <prop v="3x:0,0,0,0,0,0" k="width_map_unit_scale"/>
            <data_defined_properties>
              <Option type="Map">
                <Option value="" name="name" type="QString"/>
                <Option name="properties" type="Map">
                  <Option name="outlineColor" type="Map">
                    <Option value="true" name="active" type="bool"/>
                    <Option value="project_color('preto-0_0-0-0_#000000')" name="expression" type="QString"/>
                    <Option value="3" name="type" type="int"/>
                  </Option>
                </Option>
                <Option value="collection" name="type" type="QString"/>
              </Option>
            </data_defined_properties>
          </layer>
          <layer enabled="1" locked="0" class="MarkerLine" pass="0">
            <Option type="Map">
              <Option value="4" name="average_angle_length" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="average_angle_map_unit_scale" type="QString"/>
              <Option value="MM" name="average_angle_unit" type="QString"/>
              <Option value="15" name="interval" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="interval_map_unit_scale" type="QString"/>
              <Option value="MM" name="interval_unit" type="QString"/>
              <Option value="0" name="offset" type="QString"/>
              <Option value="4" name="offset_along_line" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="offset_along_line_map_unit_scale" type="QString"/>
              <Option value="MM" name="offset_along_line_unit" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="offset_map_unit_scale" type="QString"/>
              <Option value="MM" name="offset_unit" type="QString"/>
              <Option value="true" name="place_on_every_part" type="bool"/>
              <Option value="Interval" name="placements" type="QString"/>
              <Option value="0" name="ring_filter" type="QString"/>
              <Option value="1" name="rotate" type="QString"/>
            </Option>
            <prop v="4" k="average_angle_length"/>
            <prop v="3x:0,0,0,0,0,0" k="average_angle_map_unit_scale"/>
            <prop v="MM" k="average_angle_unit"/>
            <prop v="15" k="interval"/>
            <prop v="3x:0,0,0,0,0,0" k="interval_map_unit_scale"/>
            <prop v="MM" k="interval_unit"/>
            <prop v="0" k="offset"/>
            <prop v="4" k="offset_along_line"/>
            <prop v="3x:0,0,0,0,0,0" k="offset_along_line_map_unit_scale"/>
            <prop v="MM" k="offset_along_line_unit"/>
            <prop v="3x:0,0,0,0,0,0" k="offset_map_unit_scale"/>
            <prop v="MM" k="offset_unit"/>
            <prop v="true" k="place_on_every_part"/>
            <prop v="Interval" k="placements"/>
            <prop v="0" k="ring_filter"/>
            <prop v="1" k="rotate"/>
            <data_defined_properties>
              <Option type="Map">
                <Option value="" name="name" type="QString"/>
                <Option name="properties"/>
                <Option value="collection" name="type" type="QString"/>
              </Option>
            </data_defined_properties>
            <symbol force_rhr="0" name="@3@2" alpha="1" type="marker" clip_to_extent="1">
              <data_defined_properties>
                <Option type="Map">
                  <Option value="" name="name" type="QString"/>
                  <Option name="properties"/>
                  <Option value="collection" name="type" type="QString"/>
                </Option>
              </data_defined_properties>
              <layer enabled="1" locked="0" class="SimpleMarker" pass="0">
                <Option type="Map">
                  <Option value="0" name="angle" type="QString"/>
                  <Option value="square" name="cap_style" type="QString"/>
                  <Option value="0,0,0,255" name="color" type="QString"/>
                  <Option value="1" name="horizontal_anchor_point" type="QString"/>
                  <Option value="bevel" name="joinstyle" type="QString"/>
                  <Option value="circle" name="name" type="QString"/>
                  <Option value="0,0" name="offset" type="QString"/>
                  <Option value="3x:0,0,0,0,0,0" name="offset_map_unit_scale" type="QString"/>
                  <Option value="MM" name="offset_unit" type="QString"/>
                  <Option value="35,35,35,255" name="outline_color" type="QString"/>
                  <Option value="no" name="outline_style" type="QString"/>
                  <Option value="0" name="outline_width" type="QString"/>
                  <Option value="3x:0,0,0,0,0,0" name="outline_width_map_unit_scale" type="QString"/>
                  <Option value="MM" name="outline_width_unit" type="QString"/>
                  <Option value="diameter" name="scale_method" type="QString"/>
                  <Option value="0.25" name="size" type="QString"/>
                  <Option value="3x:0,0,0,0,0,0" name="size_map_unit_scale" type="QString"/>
                  <Option value="MM" name="size_unit" type="QString"/>
                  <Option value="1" name="vertical_anchor_point" type="QString"/>
                </Option>
                <prop v="0" k="angle"/>
                <prop v="square" k="cap_style"/>
                <prop v="0,0,0,255" k="color"/>
                <prop v="1" k="horizontal_anchor_point"/>
                <prop v="bevel" k="joinstyle"/>
                <prop v="circle" k="name"/>
                <prop v="0,0" k="offset"/>
                <prop v="3x:0,0,0,0,0,0" k="offset_map_unit_scale"/>
                <prop v="MM" k="offset_unit"/>
                <prop v="35,35,35,255" k="outline_color"/>
                <prop v="no" k="outline_style"/>
                <prop v="0" k="outline_width"/>
                <prop v="3x:0,0,0,0,0,0" k="outline_width_map_unit_scale"/>
                <prop v="MM" k="outline_width_unit"/>
                <prop v="diameter" k="scale_method"/>
                <prop v="0.25" k="size"/>
                <prop v="3x:0,0,0,0,0,0" k="size_map_unit_scale"/>
                <prop v="MM" k="size_unit"/>
                <prop v="1" k="vertical_anchor_point"/>
                <data_defined_properties>
                  <Option type="Map">
                    <Option value="" name="name" type="QString"/>
                    <Option name="properties" type="Map">
                      <Option name="fillColor" type="Map">
                        <Option value="true" name="active" type="bool"/>
                        <Option value="project_color('preto-0_0-0-0_#000000')" name="expression" type="QString"/>
                        <Option value="3" name="type" type="int"/>
                      </Option>
                      <Option name="outlineColor" type="Map">
                        <Option value="true" name="active" type="bool"/>
                        <Option value="project_color('preto-0_0-0-0_#000000')" name="expression" type="QString"/>
                        <Option value="3" name="type" type="int"/>
                      </Option>
                    </Option>
                    <Option value="collection" name="type" type="QString"/>
                  </Option>
                </data_defined_properties>
              </layer>
            </symbol>
          </layer>
        </symbol>
        <symbol force_rhr="0" name="4" alpha="1" type="line" clip_to_extent="1">
          <data_defined_properties>
            <Option type="Map">
              <Option value="" name="name" type="QString"/>
              <Option name="properties"/>
              <Option value="collection" name="type" type="QString"/>
            </Option>
          </data_defined_properties>
          <layer enabled="1" locked="0" class="SimpleLine" pass="0">
            <Option type="Map">
              <Option value="0" name="align_dash_pattern" type="QString"/>
              <Option value="square" name="capstyle" type="QString"/>
              <Option value="5;2" name="customdash" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="customdash_map_unit_scale" type="QString"/>
              <Option value="MM" name="customdash_unit" type="QString"/>
              <Option value="0" name="dash_pattern_offset" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="dash_pattern_offset_map_unit_scale" type="QString"/>
              <Option value="MM" name="dash_pattern_offset_unit" type="QString"/>
              <Option value="0" name="draw_inside_polygon" type="QString"/>
              <Option value="bevel" name="joinstyle" type="QString"/>
              <Option value="148,148,148,255" name="line_color" type="QString"/>
              <Option value="solid" name="line_style" type="QString"/>
              <Option value="1" name="line_width" type="QString"/>
              <Option value="MM" name="line_width_unit" type="QString"/>
              <Option value="0" name="offset" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="offset_map_unit_scale" type="QString"/>
              <Option value="MM" name="offset_unit" type="QString"/>
              <Option value="0" name="ring_filter" type="QString"/>
              <Option value="0" name="trim_distance_end" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="trim_distance_end_map_unit_scale" type="QString"/>
              <Option value="MM" name="trim_distance_end_unit" type="QString"/>
              <Option value="0" name="trim_distance_start" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="trim_distance_start_map_unit_scale" type="QString"/>
              <Option value="MM" name="trim_distance_start_unit" type="QString"/>
              <Option value="0" name="tweak_dash_pattern_on_corners" type="QString"/>
              <Option value="0" name="use_custom_dash" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="width_map_unit_scale" type="QString"/>
            </Option>
            <prop v="0" k="align_dash_pattern"/>
            <prop v="square" k="capstyle"/>
            <prop v="5;2" k="customdash"/>
            <prop v="3x:0,0,0,0,0,0" k="customdash_map_unit_scale"/>
            <prop v="MM" k="customdash_unit"/>
            <prop v="0" k="dash_pattern_offset"/>
            <prop v="3x:0,0,0,0,0,0" k="dash_pattern_offset_map_unit_scale"/>
            <prop v="MM" k="dash_pattern_offset_unit"/>
            <prop v="0" k="draw_inside_polygon"/>
            <prop v="bevel" k="joinstyle"/>
            <prop v="148,148,148,255" k="line_color"/>
            <prop v="solid" k="line_style"/>
            <prop v="1" k="line_width"/>
            <prop v="MM" k="line_width_unit"/>
            <prop v="0" k="offset"/>
            <prop v="3x:0,0,0,0,0,0" k="offset_map_unit_scale"/>
            <prop v="MM" k="offset_unit"/>
            <prop v="0" k="ring_filter"/>
            <prop v="0" k="trim_distance_end"/>
            <prop v="3x:0,0,0,0,0,0" k="trim_distance_end_map_unit_scale"/>
            <prop v="MM" k="trim_distance_end_unit"/>
            <prop v="0" k="trim_distance_start"/>
            <prop v="3x:0,0,0,0,0,0" k="trim_distance_start_map_unit_scale"/>
            <prop v="MM" k="trim_distance_start_unit"/>
            <prop v="0" k="tweak_dash_pattern_on_corners"/>
            <prop v="0" k="use_custom_dash"/>
            <prop v="3x:0,0,0,0,0,0" k="width_map_unit_scale"/>
            <data_defined_properties>
              <Option type="Map">
                <Option value="" name="name" type="QString"/>
                <Option name="properties" type="Map">
                  <Option name="outlineColor" type="Map">
                    <Option value="true" name="active" type="bool"/>
                    <Option value="project_color('cinza-42_158-158-158_#9E9E9E')" name="expression" type="QString"/>
                    <Option value="3" name="type" type="int"/>
                  </Option>
                </Option>
                <Option value="collection" name="type" type="QString"/>
              </Option>
            </data_defined_properties>
          </layer>
          <layer enabled="1" locked="0" class="SimpleLine" pass="0">
            <Option type="Map">
              <Option value="0" name="align_dash_pattern" type="QString"/>
              <Option value="square" name="capstyle" type="QString"/>
              <Option value="3;2" name="customdash" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="customdash_map_unit_scale" type="QString"/>
              <Option value="MM" name="customdash_unit" type="QString"/>
              <Option value="0" name="dash_pattern_offset" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="dash_pattern_offset_map_unit_scale" type="QString"/>
              <Option value="MM" name="dash_pattern_offset_unit" type="QString"/>
              <Option value="0" name="draw_inside_polygon" type="QString"/>
              <Option value="bevel" name="joinstyle" type="QString"/>
              <Option value="0,0,0,255" name="line_color" type="QString"/>
              <Option value="solid" name="line_style" type="QString"/>
              <Option value="0.15" name="line_width" type="QString"/>
              <Option value="MM" name="line_width_unit" type="QString"/>
              <Option value="0" name="offset" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="offset_map_unit_scale" type="QString"/>
              <Option value="MM" name="offset_unit" type="QString"/>
              <Option value="0" name="ring_filter" type="QString"/>
              <Option value="0" name="trim_distance_end" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="trim_distance_end_map_unit_scale" type="QString"/>
              <Option value="MM" name="trim_distance_end_unit" type="QString"/>
              <Option value="0" name="trim_distance_start" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="trim_distance_start_map_unit_scale" type="QString"/>
              <Option value="MM" name="trim_distance_start_unit" type="QString"/>
              <Option value="0" name="tweak_dash_pattern_on_corners" type="QString"/>
              <Option value="1" name="use_custom_dash" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="width_map_unit_scale" type="QString"/>
            </Option>
            <prop v="0" k="align_dash_pattern"/>
            <prop v="square" k="capstyle"/>
            <prop v="3;2" k="customdash"/>
            <prop v="3x:0,0,0,0,0,0" k="customdash_map_unit_scale"/>
            <prop v="MM" k="customdash_unit"/>
            <prop v="0" k="dash_pattern_offset"/>
            <prop v="3x:0,0,0,0,0,0" k="dash_pattern_offset_map_unit_scale"/>
            <prop v="MM" k="dash_pattern_offset_unit"/>
            <prop v="0" k="draw_inside_polygon"/>
            <prop v="bevel" k="joinstyle"/>
            <prop v="0,0,0,255" k="line_color"/>
            <prop v="solid" k="line_style"/>
            <prop v="0.15" k="line_width"/>
            <prop v="MM" k="line_width_unit"/>
            <prop v="0" k="offset"/>
            <prop v="3x:0,0,0,0,0,0" k="offset_map_unit_scale"/>
            <prop v="MM" k="offset_unit"/>
            <prop v="0" k="ring_filter"/>
            <prop v="0" k="trim_distance_end"/>
            <prop v="3x:0,0,0,0,0,0" k="trim_distance_end_map_unit_scale"/>
            <prop v="MM" k="trim_distance_end_unit"/>
            <prop v="0" k="trim_distance_start"/>
            <prop v="3x:0,0,0,0,0,0" k="trim_distance_start_map_unit_scale"/>
            <prop v="MM" k="trim_distance_start_unit"/>
            <prop v="0" k="tweak_dash_pattern_on_corners"/>
            <prop v="1" k="use_custom_dash"/>
            <prop v="3x:0,0,0,0,0,0" k="width_map_unit_scale"/>
            <data_defined_properties>
              <Option type="Map">
                <Option value="" name="name" type="QString"/>
                <Option name="properties" type="Map">
                  <Option name="outlineColor" type="Map">
                    <Option value="true" name="active" type="bool"/>
                    <Option value="project_color('preto-0_0-0-0_#000000')" name="expression" type="QString"/>
                    <Option value="3" name="type" type="int"/>
                  </Option>
                </Option>
                <Option value="collection" name="type" type="QString"/>
              </Option>
            </data_defined_properties>
          </layer>
          <layer enabled="1" locked="0" class="MarkerLine" pass="0">
            <Option type="Map">
              <Option value="4" name="average_angle_length" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="average_angle_map_unit_scale" type="QString"/>
              <Option value="MM" name="average_angle_unit" type="QString"/>
              <Option value="5" name="interval" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="interval_map_unit_scale" type="QString"/>
              <Option value="MM" name="interval_unit" type="QString"/>
              <Option value="0" name="offset" type="QString"/>
              <Option value="4" name="offset_along_line" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="offset_along_line_map_unit_scale" type="QString"/>
              <Option value="MM" name="offset_along_line_unit" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="offset_map_unit_scale" type="QString"/>
              <Option value="MM" name="offset_unit" type="QString"/>
              <Option value="false" name="place_on_every_part" type="bool"/>
              <Option value="Interval" name="placements" type="QString"/>
              <Option value="0" name="ring_filter" type="QString"/>
              <Option value="1" name="rotate" type="QString"/>
            </Option>
            <prop v="4" k="average_angle_length"/>
            <prop v="3x:0,0,0,0,0,0" k="average_angle_map_unit_scale"/>
            <prop v="MM" k="average_angle_unit"/>
            <prop v="5" k="interval"/>
            <prop v="3x:0,0,0,0,0,0" k="interval_map_unit_scale"/>
            <prop v="MM" k="interval_unit"/>
            <prop v="0" k="offset"/>
            <prop v="4" k="offset_along_line"/>
            <prop v="3x:0,0,0,0,0,0" k="offset_along_line_map_unit_scale"/>
            <prop v="MM" k="offset_along_line_unit"/>
            <prop v="3x:0,0,0,0,0,0" k="offset_map_unit_scale"/>
            <prop v="MM" k="offset_unit"/>
            <prop v="false" k="place_on_every_part"/>
            <prop v="Interval" k="placements"/>
            <prop v="0" k="ring_filter"/>
            <prop v="1" k="rotate"/>
            <data_defined_properties>
              <Option type="Map">
                <Option value="" name="name" type="QString"/>
                <Option name="properties"/>
                <Option value="collection" name="type" type="QString"/>
              </Option>
            </data_defined_properties>
            <symbol force_rhr="0" name="@4@2" alpha="1" type="marker" clip_to_extent="1">
              <data_defined_properties>
                <Option type="Map">
                  <Option value="" name="name" type="QString"/>
                  <Option name="properties"/>
                  <Option value="collection" name="type" type="QString"/>
                </Option>
              </data_defined_properties>
              <layer enabled="1" locked="0" class="SimpleMarker" pass="0">
                <Option type="Map">
                  <Option value="0" name="angle" type="QString"/>
                  <Option value="square" name="cap_style" type="QString"/>
                  <Option value="0,0,0,255" name="color" type="QString"/>
                  <Option value="1" name="horizontal_anchor_point" type="QString"/>
                  <Option value="bevel" name="joinstyle" type="QString"/>
                  <Option value="circle" name="name" type="QString"/>
                  <Option value="0,0" name="offset" type="QString"/>
                  <Option value="3x:0,0,0,0,0,0" name="offset_map_unit_scale" type="QString"/>
                  <Option value="MM" name="offset_unit" type="QString"/>
                  <Option value="35,35,35,255" name="outline_color" type="QString"/>
                  <Option value="no" name="outline_style" type="QString"/>
                  <Option value="0" name="outline_width" type="QString"/>
                  <Option value="3x:0,0,0,0,0,0" name="outline_width_map_unit_scale" type="QString"/>
                  <Option value="MM" name="outline_width_unit" type="QString"/>
                  <Option value="diameter" name="scale_method" type="QString"/>
                  <Option value="0.25" name="size" type="QString"/>
                  <Option value="3x:0,0,0,0,0,0" name="size_map_unit_scale" type="QString"/>
                  <Option value="MM" name="size_unit" type="QString"/>
                  <Option value="1" name="vertical_anchor_point" type="QString"/>
                </Option>
                <prop v="0" k="angle"/>
                <prop v="square" k="cap_style"/>
                <prop v="0,0,0,255" k="color"/>
                <prop v="1" k="horizontal_anchor_point"/>
                <prop v="bevel" k="joinstyle"/>
                <prop v="circle" k="name"/>
                <prop v="0,0" k="offset"/>
                <prop v="3x:0,0,0,0,0,0" k="offset_map_unit_scale"/>
                <prop v="MM" k="offset_unit"/>
                <prop v="35,35,35,255" k="outline_color"/>
                <prop v="no" k="outline_style"/>
                <prop v="0" k="outline_width"/>
                <prop v="3x:0,0,0,0,0,0" k="outline_width_map_unit_scale"/>
                <prop v="MM" k="outline_width_unit"/>
                <prop v="diameter" k="scale_method"/>
                <prop v="0.25" k="size"/>
                <prop v="3x:0,0,0,0,0,0" k="size_map_unit_scale"/>
                <prop v="MM" k="size_unit"/>
                <prop v="1" k="vertical_anchor_point"/>
                <data_defined_properties>
                  <Option type="Map">
                    <Option value="" name="name" type="QString"/>
                    <Option name="properties" type="Map">
                      <Option name="fillColor" type="Map">
                        <Option value="true" name="active" type="bool"/>
                        <Option value="project_color('preto-0_0-0-0_#000000')" name="expression" type="QString"/>
                        <Option value="3" name="type" type="int"/>
                      </Option>
                      <Option name="outlineColor" type="Map">
                        <Option value="true" name="active" type="bool"/>
                        <Option value="project_color('preto-0_0-0-0_#000000')" name="expression" type="QString"/>
                        <Option value="3" name="type" type="int"/>
                      </Option>
                    </Option>
                    <Option value="collection" name="type" type="QString"/>
                  </Option>
                </data_defined_properties>
              </layer>
            </symbol>
          </layer>
        </symbol>
        <symbol force_rhr="0" name="5" alpha="1" type="line" clip_to_extent="1">
          <data_defined_properties>
            <Option type="Map">
              <Option value="" name="name" type="QString"/>
              <Option name="properties"/>
              <Option value="collection" name="type" type="QString"/>
            </Option>
          </data_defined_properties>
          <layer enabled="1" locked="0" class="SimpleLine" pass="0">
            <Option type="Map">
              <Option value="0" name="align_dash_pattern" type="QString"/>
              <Option value="square" name="capstyle" type="QString"/>
              <Option value="5;10" name="customdash" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="customdash_map_unit_scale" type="QString"/>
              <Option value="MM" name="customdash_unit" type="QString"/>
              <Option value="0" name="dash_pattern_offset" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="dash_pattern_offset_map_unit_scale" type="QString"/>
              <Option value="MM" name="dash_pattern_offset_unit" type="QString"/>
              <Option value="0" name="draw_inside_polygon" type="QString"/>
              <Option value="bevel" name="joinstyle" type="QString"/>
              <Option value="148,148,148,255" name="line_color" type="QString"/>
              <Option value="solid" name="line_style" type="QString"/>
              <Option value="1" name="line_width" type="QString"/>
              <Option value="MM" name="line_width_unit" type="QString"/>
              <Option value="0" name="offset" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="offset_map_unit_scale" type="QString"/>
              <Option value="MM" name="offset_unit" type="QString"/>
              <Option value="0" name="ring_filter" type="QString"/>
              <Option value="0" name="trim_distance_end" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="trim_distance_end_map_unit_scale" type="QString"/>
              <Option value="MM" name="trim_distance_end_unit" type="QString"/>
              <Option value="0" name="trim_distance_start" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="trim_distance_start_map_unit_scale" type="QString"/>
              <Option value="MM" name="trim_distance_start_unit" type="QString"/>
              <Option value="0" name="tweak_dash_pattern_on_corners" type="QString"/>
              <Option value="1" name="use_custom_dash" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="width_map_unit_scale" type="QString"/>
            </Option>
            <prop v="0" k="align_dash_pattern"/>
            <prop v="square" k="capstyle"/>
            <prop v="5;10" k="customdash"/>
            <prop v="3x:0,0,0,0,0,0" k="customdash_map_unit_scale"/>
            <prop v="MM" k="customdash_unit"/>
            <prop v="0" k="dash_pattern_offset"/>
            <prop v="3x:0,0,0,0,0,0" k="dash_pattern_offset_map_unit_scale"/>
            <prop v="MM" k="dash_pattern_offset_unit"/>
            <prop v="0" k="draw_inside_polygon"/>
            <prop v="bevel" k="joinstyle"/>
            <prop v="148,148,148,255" k="line_color"/>
            <prop v="solid" k="line_style"/>
            <prop v="1" k="line_width"/>
            <prop v="MM" k="line_width_unit"/>
            <prop v="0" k="offset"/>
            <prop v="3x:0,0,0,0,0,0" k="offset_map_unit_scale"/>
            <prop v="MM" k="offset_unit"/>
            <prop v="0" k="ring_filter"/>
            <prop v="0" k="trim_distance_end"/>
            <prop v="3x:0,0,0,0,0,0" k="trim_distance_end_map_unit_scale"/>
            <prop v="MM" k="trim_distance_end_unit"/>
            <prop v="0" k="trim_distance_start"/>
            <prop v="3x:0,0,0,0,0,0" k="trim_distance_start_map_unit_scale"/>
            <prop v="MM" k="trim_distance_start_unit"/>
            <prop v="0" k="tweak_dash_pattern_on_corners"/>
            <prop v="1" k="use_custom_dash"/>
            <prop v="3x:0,0,0,0,0,0" k="width_map_unit_scale"/>
            <data_defined_properties>
              <Option type="Map">
                <Option value="" name="name" type="QString"/>
                <Option name="properties" type="Map">
                  <Option name="outlineColor" type="Map">
                    <Option value="true" name="active" type="bool"/>
                    <Option value="project_color('cinza-42_158-158-158_#9E9E9E')" name="expression" type="QString"/>
                    <Option value="3" name="type" type="int"/>
                  </Option>
                </Option>
                <Option value="collection" name="type" type="QString"/>
              </Option>
            </data_defined_properties>
          </layer>
          <layer enabled="1" locked="0" class="SimpleLine" pass="0">
            <Option type="Map">
              <Option value="0" name="align_dash_pattern" type="QString"/>
              <Option value="square" name="capstyle" type="QString"/>
              <Option value="3;12" name="customdash" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="customdash_map_unit_scale" type="QString"/>
              <Option value="MM" name="customdash_unit" type="QString"/>
              <Option value="0" name="dash_pattern_offset" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="dash_pattern_offset_map_unit_scale" type="QString"/>
              <Option value="MM" name="dash_pattern_offset_unit" type="QString"/>
              <Option value="0" name="draw_inside_polygon" type="QString"/>
              <Option value="bevel" name="joinstyle" type="QString"/>
              <Option value="0,0,0,255" name="line_color" type="QString"/>
              <Option value="solid" name="line_style" type="QString"/>
              <Option value="0.15" name="line_width" type="QString"/>
              <Option value="MM" name="line_width_unit" type="QString"/>
              <Option value="0" name="offset" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="offset_map_unit_scale" type="QString"/>
              <Option value="MM" name="offset_unit" type="QString"/>
              <Option value="0" name="ring_filter" type="QString"/>
              <Option value="0" name="trim_distance_end" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="trim_distance_end_map_unit_scale" type="QString"/>
              <Option value="MM" name="trim_distance_end_unit" type="QString"/>
              <Option value="0" name="trim_distance_start" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="trim_distance_start_map_unit_scale" type="QString"/>
              <Option value="MM" name="trim_distance_start_unit" type="QString"/>
              <Option value="0" name="tweak_dash_pattern_on_corners" type="QString"/>
              <Option value="1" name="use_custom_dash" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="width_map_unit_scale" type="QString"/>
            </Option>
            <prop v="0" k="align_dash_pattern"/>
            <prop v="square" k="capstyle"/>
            <prop v="3;12" k="customdash"/>
            <prop v="3x:0,0,0,0,0,0" k="customdash_map_unit_scale"/>
            <prop v="MM" k="customdash_unit"/>
            <prop v="0" k="dash_pattern_offset"/>
            <prop v="3x:0,0,0,0,0,0" k="dash_pattern_offset_map_unit_scale"/>
            <prop v="MM" k="dash_pattern_offset_unit"/>
            <prop v="0" k="draw_inside_polygon"/>
            <prop v="bevel" k="joinstyle"/>
            <prop v="0,0,0,255" k="line_color"/>
            <prop v="solid" k="line_style"/>
            <prop v="0.15" k="line_width"/>
            <prop v="MM" k="line_width_unit"/>
            <prop v="0" k="offset"/>
            <prop v="3x:0,0,0,0,0,0" k="offset_map_unit_scale"/>
            <prop v="MM" k="offset_unit"/>
            <prop v="0" k="ring_filter"/>
            <prop v="0" k="trim_distance_end"/>
            <prop v="3x:0,0,0,0,0,0" k="trim_distance_end_map_unit_scale"/>
            <prop v="MM" k="trim_distance_end_unit"/>
            <prop v="0" k="trim_distance_start"/>
            <prop v="3x:0,0,0,0,0,0" k="trim_distance_start_map_unit_scale"/>
            <prop v="MM" k="trim_distance_start_unit"/>
            <prop v="0" k="tweak_dash_pattern_on_corners"/>
            <prop v="1" k="use_custom_dash"/>
            <prop v="3x:0,0,0,0,0,0" k="width_map_unit_scale"/>
            <data_defined_properties>
              <Option type="Map">
                <Option value="" name="name" type="QString"/>
                <Option name="properties" type="Map">
                  <Option name="outlineColor" type="Map">
                    <Option value="true" name="active" type="bool"/>
                    <Option value="project_color('preto-0_0-0-0_#000000')" name="expression" type="QString"/>
                    <Option value="3" name="type" type="int"/>
                  </Option>
                </Option>
                <Option value="collection" name="type" type="QString"/>
              </Option>
            </data_defined_properties>
          </layer>
          <layer enabled="1" locked="0" class="MarkerLine" pass="0">
            <Option type="Map">
              <Option value="4" name="average_angle_length" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="average_angle_map_unit_scale" type="QString"/>
              <Option value="MM" name="average_angle_unit" type="QString"/>
              <Option value="15" name="interval" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="interval_map_unit_scale" type="QString"/>
              <Option value="MM" name="interval_unit" type="QString"/>
              <Option value="0" name="offset" type="QString"/>
              <Option value="4" name="offset_along_line" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="offset_along_line_map_unit_scale" type="QString"/>
              <Option value="MM" name="offset_along_line_unit" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="offset_map_unit_scale" type="QString"/>
              <Option value="MM" name="offset_unit" type="QString"/>
              <Option value="true" name="place_on_every_part" type="bool"/>
              <Option value="Interval" name="placements" type="QString"/>
              <Option value="0" name="ring_filter" type="QString"/>
              <Option value="1" name="rotate" type="QString"/>
            </Option>
            <prop v="4" k="average_angle_length"/>
            <prop v="3x:0,0,0,0,0,0" k="average_angle_map_unit_scale"/>
            <prop v="MM" k="average_angle_unit"/>
            <prop v="15" k="interval"/>
            <prop v="3x:0,0,0,0,0,0" k="interval_map_unit_scale"/>
            <prop v="MM" k="interval_unit"/>
            <prop v="0" k="offset"/>
            <prop v="4" k="offset_along_line"/>
            <prop v="3x:0,0,0,0,0,0" k="offset_along_line_map_unit_scale"/>
            <prop v="MM" k="offset_along_line_unit"/>
            <prop v="3x:0,0,0,0,0,0" k="offset_map_unit_scale"/>
            <prop v="MM" k="offset_unit"/>
            <prop v="true" k="place_on_every_part"/>
            <prop v="Interval" k="placements"/>
            <prop v="0" k="ring_filter"/>
            <prop v="1" k="rotate"/>
            <data_defined_properties>
              <Option type="Map">
                <Option value="" name="name" type="QString"/>
                <Option name="properties"/>
                <Option value="collection" name="type" type="QString"/>
              </Option>
            </data_defined_properties>
            <symbol force_rhr="0" name="@5@2" alpha="1" type="marker" clip_to_extent="1">
              <data_defined_properties>
                <Option type="Map">
                  <Option value="" name="name" type="QString"/>
                  <Option name="properties"/>
                  <Option value="collection" name="type" type="QString"/>
                </Option>
              </data_defined_properties>
              <layer enabled="1" locked="0" class="SimpleMarker" pass="0">
                <Option type="Map">
                  <Option value="0" name="angle" type="QString"/>
                  <Option value="square" name="cap_style" type="QString"/>
                  <Option value="0,0,0,255" name="color" type="QString"/>
                  <Option value="1" name="horizontal_anchor_point" type="QString"/>
                  <Option value="bevel" name="joinstyle" type="QString"/>
                  <Option value="circle" name="name" type="QString"/>
                  <Option value="0,0" name="offset" type="QString"/>
                  <Option value="3x:0,0,0,0,0,0" name="offset_map_unit_scale" type="QString"/>
                  <Option value="MM" name="offset_unit" type="QString"/>
                  <Option value="35,35,35,255" name="outline_color" type="QString"/>
                  <Option value="no" name="outline_style" type="QString"/>
                  <Option value="0" name="outline_width" type="QString"/>
                  <Option value="3x:0,0,0,0,0,0" name="outline_width_map_unit_scale" type="QString"/>
                  <Option value="MM" name="outline_width_unit" type="QString"/>
                  <Option value="diameter" name="scale_method" type="QString"/>
                  <Option value="0.25" name="size" type="QString"/>
                  <Option value="3x:0,0,0,0,0,0" name="size_map_unit_scale" type="QString"/>
                  <Option value="MM" name="size_unit" type="QString"/>
                  <Option value="1" name="vertical_anchor_point" type="QString"/>
                </Option>
                <prop v="0" k="angle"/>
                <prop v="square" k="cap_style"/>
                <prop v="0,0,0,255" k="color"/>
                <prop v="1" k="horizontal_anchor_point"/>
                <prop v="bevel" k="joinstyle"/>
                <prop v="circle" k="name"/>
                <prop v="0,0" k="offset"/>
                <prop v="3x:0,0,0,0,0,0" k="offset_map_unit_scale"/>
                <prop v="MM" k="offset_unit"/>
                <prop v="35,35,35,255" k="outline_color"/>
                <prop v="no" k="outline_style"/>
                <prop v="0" k="outline_width"/>
                <prop v="3x:0,0,0,0,0,0" k="outline_width_map_unit_scale"/>
                <prop v="MM" k="outline_width_unit"/>
                <prop v="diameter" k="scale_method"/>
                <prop v="0.25" k="size"/>
                <prop v="3x:0,0,0,0,0,0" k="size_map_unit_scale"/>
                <prop v="MM" k="size_unit"/>
                <prop v="1" k="vertical_anchor_point"/>
                <data_defined_properties>
                  <Option type="Map">
                    <Option value="" name="name" type="QString"/>
                    <Option name="properties" type="Map">
                      <Option name="fillColor" type="Map">
                        <Option value="true" name="active" type="bool"/>
                        <Option value="project_color('preto-0_0-0-0_#000000')" name="expression" type="QString"/>
                        <Option value="3" name="type" type="int"/>
                      </Option>
                      <Option name="outlineColor" type="Map">
                        <Option value="true" name="active" type="bool"/>
                        <Option value="project_color('preto-0_0-0-0_#000000')" name="expression" type="QString"/>
                        <Option value="3" name="type" type="int"/>
                      </Option>
                    </Option>
                    <Option value="collection" name="type" type="QString"/>
                  </Option>
                </data_defined_properties>
              </layer>
            </symbol>
          </layer>
        </symbol>
        <symbol force_rhr="0" name="6" alpha="1" type="line" clip_to_extent="1">
          <data_defined_properties>
            <Option type="Map">
              <Option value="" name="name" type="QString"/>
              <Option name="properties"/>
              <Option value="collection" name="type" type="QString"/>
            </Option>
          </data_defined_properties>
          <layer enabled="1" locked="0" class="SimpleLine" pass="0">
            <Option type="Map">
              <Option value="0" name="align_dash_pattern" type="QString"/>
              <Option value="square" name="capstyle" type="QString"/>
              <Option value="5;2" name="customdash" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="customdash_map_unit_scale" type="QString"/>
              <Option value="MM" name="customdash_unit" type="QString"/>
              <Option value="0" name="dash_pattern_offset" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="dash_pattern_offset_map_unit_scale" type="QString"/>
              <Option value="MM" name="dash_pattern_offset_unit" type="QString"/>
              <Option value="0" name="draw_inside_polygon" type="QString"/>
              <Option value="bevel" name="joinstyle" type="QString"/>
              <Option value="194,151,165,255" name="line_color" type="QString"/>
              <Option value="solid" name="line_style" type="QString"/>
              <Option value="1" name="line_width" type="QString"/>
              <Option value="MM" name="line_width_unit" type="QString"/>
              <Option value="0" name="offset" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="offset_map_unit_scale" type="QString"/>
              <Option value="MM" name="offset_unit" type="QString"/>
              <Option value="0" name="ring_filter" type="QString"/>
              <Option value="0" name="trim_distance_end" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="trim_distance_end_map_unit_scale" type="QString"/>
              <Option value="MM" name="trim_distance_end_unit" type="QString"/>
              <Option value="0" name="trim_distance_start" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="trim_distance_start_map_unit_scale" type="QString"/>
              <Option value="MM" name="trim_distance_start_unit" type="QString"/>
              <Option value="0" name="tweak_dash_pattern_on_corners" type="QString"/>
              <Option value="0" name="use_custom_dash" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="width_map_unit_scale" type="QString"/>
            </Option>
            <prop v="0" k="align_dash_pattern"/>
            <prop v="square" k="capstyle"/>
            <prop v="5;2" k="customdash"/>
            <prop v="3x:0,0,0,0,0,0" k="customdash_map_unit_scale"/>
            <prop v="MM" k="customdash_unit"/>
            <prop v="0" k="dash_pattern_offset"/>
            <prop v="3x:0,0,0,0,0,0" k="dash_pattern_offset_map_unit_scale"/>
            <prop v="MM" k="dash_pattern_offset_unit"/>
            <prop v="0" k="draw_inside_polygon"/>
            <prop v="bevel" k="joinstyle"/>
            <prop v="194,151,165,255" k="line_color"/>
            <prop v="solid" k="line_style"/>
            <prop v="1" k="line_width"/>
            <prop v="MM" k="line_width_unit"/>
            <prop v="0" k="offset"/>
            <prop v="3x:0,0,0,0,0,0" k="offset_map_unit_scale"/>
            <prop v="MM" k="offset_unit"/>
            <prop v="0" k="ring_filter"/>
            <prop v="0" k="trim_distance_end"/>
            <prop v="3x:0,0,0,0,0,0" k="trim_distance_end_map_unit_scale"/>
            <prop v="MM" k="trim_distance_end_unit"/>
            <prop v="0" k="trim_distance_start"/>
            <prop v="3x:0,0,0,0,0,0" k="trim_distance_start_map_unit_scale"/>
            <prop v="MM" k="trim_distance_start_unit"/>
            <prop v="0" k="tweak_dash_pattern_on_corners"/>
            <prop v="0" k="use_custom_dash"/>
            <prop v="3x:0,0,0,0,0,0" k="width_map_unit_scale"/>
            <data_defined_properties>
              <Option type="Map">
                <Option value="" name="name" type="QString"/>
                <Option name="properties" type="Map">
                  <Option name="outlineColor" type="Map">
                    <Option value="true" name="active" type="bool"/>
                    <Option value="project_color('cinza-42_158-158-158_#9E9E9E')" name="expression" type="QString"/>
                    <Option value="3" name="type" type="int"/>
                  </Option>
                </Option>
                <Option value="collection" name="type" type="QString"/>
              </Option>
            </data_defined_properties>
          </layer>
          <layer enabled="1" locked="0" class="SimpleLine" pass="0">
            <Option type="Map">
              <Option value="0" name="align_dash_pattern" type="QString"/>
              <Option value="square" name="capstyle" type="QString"/>
              <Option value="3;2" name="customdash" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="customdash_map_unit_scale" type="QString"/>
              <Option value="MM" name="customdash_unit" type="QString"/>
              <Option value="0" name="dash_pattern_offset" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="dash_pattern_offset_map_unit_scale" type="QString"/>
              <Option value="MM" name="dash_pattern_offset_unit" type="QString"/>
              <Option value="0" name="draw_inside_polygon" type="QString"/>
              <Option value="bevel" name="joinstyle" type="QString"/>
              <Option value="0,0,0,255" name="line_color" type="QString"/>
              <Option value="solid" name="line_style" type="QString"/>
              <Option value="0.15" name="line_width" type="QString"/>
              <Option value="MM" name="line_width_unit" type="QString"/>
              <Option value="0" name="offset" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="offset_map_unit_scale" type="QString"/>
              <Option value="MM" name="offset_unit" type="QString"/>
              <Option value="0" name="ring_filter" type="QString"/>
              <Option value="0" name="trim_distance_end" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="trim_distance_end_map_unit_scale" type="QString"/>
              <Option value="MM" name="trim_distance_end_unit" type="QString"/>
              <Option value="0" name="trim_distance_start" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="trim_distance_start_map_unit_scale" type="QString"/>
              <Option value="MM" name="trim_distance_start_unit" type="QString"/>
              <Option value="0" name="tweak_dash_pattern_on_corners" type="QString"/>
              <Option value="1" name="use_custom_dash" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="width_map_unit_scale" type="QString"/>
            </Option>
            <prop v="0" k="align_dash_pattern"/>
            <prop v="square" k="capstyle"/>
            <prop v="3;2" k="customdash"/>
            <prop v="3x:0,0,0,0,0,0" k="customdash_map_unit_scale"/>
            <prop v="MM" k="customdash_unit"/>
            <prop v="0" k="dash_pattern_offset"/>
            <prop v="3x:0,0,0,0,0,0" k="dash_pattern_offset_map_unit_scale"/>
            <prop v="MM" k="dash_pattern_offset_unit"/>
            <prop v="0" k="draw_inside_polygon"/>
            <prop v="bevel" k="joinstyle"/>
            <prop v="0,0,0,255" k="line_color"/>
            <prop v="solid" k="line_style"/>
            <prop v="0.15" k="line_width"/>
            <prop v="MM" k="line_width_unit"/>
            <prop v="0" k="offset"/>
            <prop v="3x:0,0,0,0,0,0" k="offset_map_unit_scale"/>
            <prop v="MM" k="offset_unit"/>
            <prop v="0" k="ring_filter"/>
            <prop v="0" k="trim_distance_end"/>
            <prop v="3x:0,0,0,0,0,0" k="trim_distance_end_map_unit_scale"/>
            <prop v="MM" k="trim_distance_end_unit"/>
            <prop v="0" k="trim_distance_start"/>
            <prop v="3x:0,0,0,0,0,0" k="trim_distance_start_map_unit_scale"/>
            <prop v="MM" k="trim_distance_start_unit"/>
            <prop v="0" k="tweak_dash_pattern_on_corners"/>
            <prop v="1" k="use_custom_dash"/>
            <prop v="3x:0,0,0,0,0,0" k="width_map_unit_scale"/>
            <data_defined_properties>
              <Option type="Map">
                <Option value="" name="name" type="QString"/>
                <Option name="properties" type="Map">
                  <Option name="outlineColor" type="Map">
                    <Option value="true" name="active" type="bool"/>
                    <Option value="project_color('preto-0_0-0-0_#000000')" name="expression" type="QString"/>
                    <Option value="3" name="type" type="int"/>
                  </Option>
                </Option>
                <Option value="collection" name="type" type="QString"/>
              </Option>
            </data_defined_properties>
          </layer>
          <layer enabled="1" locked="0" class="MarkerLine" pass="0">
            <Option type="Map">
              <Option value="4" name="average_angle_length" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="average_angle_map_unit_scale" type="QString"/>
              <Option value="MM" name="average_angle_unit" type="QString"/>
              <Option value="5" name="interval" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="interval_map_unit_scale" type="QString"/>
              <Option value="MM" name="interval_unit" type="QString"/>
              <Option value="0" name="offset" type="QString"/>
              <Option value="4" name="offset_along_line" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="offset_along_line_map_unit_scale" type="QString"/>
              <Option value="MM" name="offset_along_line_unit" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="offset_map_unit_scale" type="QString"/>
              <Option value="MM" name="offset_unit" type="QString"/>
              <Option value="false" name="place_on_every_part" type="bool"/>
              <Option value="Interval" name="placements" type="QString"/>
              <Option value="0" name="ring_filter" type="QString"/>
              <Option value="1" name="rotate" type="QString"/>
            </Option>
            <prop v="4" k="average_angle_length"/>
            <prop v="3x:0,0,0,0,0,0" k="average_angle_map_unit_scale"/>
            <prop v="MM" k="average_angle_unit"/>
            <prop v="5" k="interval"/>
            <prop v="3x:0,0,0,0,0,0" k="interval_map_unit_scale"/>
            <prop v="MM" k="interval_unit"/>
            <prop v="0" k="offset"/>
            <prop v="4" k="offset_along_line"/>
            <prop v="3x:0,0,0,0,0,0" k="offset_along_line_map_unit_scale"/>
            <prop v="MM" k="offset_along_line_unit"/>
            <prop v="3x:0,0,0,0,0,0" k="offset_map_unit_scale"/>
            <prop v="MM" k="offset_unit"/>
            <prop v="false" k="place_on_every_part"/>
            <prop v="Interval" k="placements"/>
            <prop v="0" k="ring_filter"/>
            <prop v="1" k="rotate"/>
            <data_defined_properties>
              <Option type="Map">
                <Option value="" name="name" type="QString"/>
                <Option name="properties"/>
                <Option value="collection" name="type" type="QString"/>
              </Option>
            </data_defined_properties>
            <symbol force_rhr="0" name="@6@2" alpha="1" type="marker" clip_to_extent="1">
              <data_defined_properties>
                <Option type="Map">
                  <Option value="" name="name" type="QString"/>
                  <Option name="properties"/>
                  <Option value="collection" name="type" type="QString"/>
                </Option>
              </data_defined_properties>
              <layer enabled="1" locked="0" class="SimpleMarker" pass="0">
                <Option type="Map">
                  <Option value="0" name="angle" type="QString"/>
                  <Option value="square" name="cap_style" type="QString"/>
                  <Option value="0,0,0,255" name="color" type="QString"/>
                  <Option value="1" name="horizontal_anchor_point" type="QString"/>
                  <Option value="bevel" name="joinstyle" type="QString"/>
                  <Option value="circle" name="name" type="QString"/>
                  <Option value="0,0" name="offset" type="QString"/>
                  <Option value="3x:0,0,0,0,0,0" name="offset_map_unit_scale" type="QString"/>
                  <Option value="MM" name="offset_unit" type="QString"/>
                  <Option value="35,35,35,255" name="outline_color" type="QString"/>
                  <Option value="no" name="outline_style" type="QString"/>
                  <Option value="0" name="outline_width" type="QString"/>
                  <Option value="3x:0,0,0,0,0,0" name="outline_width_map_unit_scale" type="QString"/>
                  <Option value="MM" name="outline_width_unit" type="QString"/>
                  <Option value="diameter" name="scale_method" type="QString"/>
                  <Option value="0.25" name="size" type="QString"/>
                  <Option value="3x:0,0,0,0,0,0" name="size_map_unit_scale" type="QString"/>
                  <Option value="MM" name="size_unit" type="QString"/>
                  <Option value="1" name="vertical_anchor_point" type="QString"/>
                </Option>
                <prop v="0" k="angle"/>
                <prop v="square" k="cap_style"/>
                <prop v="0,0,0,255" k="color"/>
                <prop v="1" k="horizontal_anchor_point"/>
                <prop v="bevel" k="joinstyle"/>
                <prop v="circle" k="name"/>
                <prop v="0,0" k="offset"/>
                <prop v="3x:0,0,0,0,0,0" k="offset_map_unit_scale"/>
                <prop v="MM" k="offset_unit"/>
                <prop v="35,35,35,255" k="outline_color"/>
                <prop v="no" k="outline_style"/>
                <prop v="0" k="outline_width"/>
                <prop v="3x:0,0,0,0,0,0" k="outline_width_map_unit_scale"/>
                <prop v="MM" k="outline_width_unit"/>
                <prop v="diameter" k="scale_method"/>
                <prop v="0.25" k="size"/>
                <prop v="3x:0,0,0,0,0,0" k="size_map_unit_scale"/>
                <prop v="MM" k="size_unit"/>
                <prop v="1" k="vertical_anchor_point"/>
                <data_defined_properties>
                  <Option type="Map">
                    <Option value="" name="name" type="QString"/>
                    <Option name="properties" type="Map">
                      <Option name="fillColor" type="Map">
                        <Option value="true" name="active" type="bool"/>
                        <Option value="project_color('preto-0_0-0-0_#000000')" name="expression" type="QString"/>
                        <Option value="3" name="type" type="int"/>
                      </Option>
                      <Option name="outlineColor" type="Map">
                        <Option value="true" name="active" type="bool"/>
                        <Option value="project_color('preto-0_0-0-0_#000000')" name="expression" type="QString"/>
                        <Option value="3" name="type" type="int"/>
                      </Option>
                    </Option>
                    <Option value="collection" name="type" type="QString"/>
                  </Option>
                </data_defined_properties>
              </layer>
            </symbol>
          </layer>
        </symbol>
        <symbol force_rhr="0" name="7" alpha="1" type="line" clip_to_extent="1">
          <data_defined_properties>
            <Option type="Map">
              <Option value="" name="name" type="QString"/>
              <Option name="properties"/>
              <Option value="collection" name="type" type="QString"/>
            </Option>
          </data_defined_properties>
          <layer enabled="1" locked="0" class="SimpleLine" pass="0">
            <Option type="Map">
              <Option value="0" name="align_dash_pattern" type="QString"/>
              <Option value="square" name="capstyle" type="QString"/>
              <Option value="5;10" name="customdash" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="customdash_map_unit_scale" type="QString"/>
              <Option value="MM" name="customdash_unit" type="QString"/>
              <Option value="0" name="dash_pattern_offset" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="dash_pattern_offset_map_unit_scale" type="QString"/>
              <Option value="MM" name="dash_pattern_offset_unit" type="QString"/>
              <Option value="0" name="draw_inside_polygon" type="QString"/>
              <Option value="bevel" name="joinstyle" type="QString"/>
              <Option value="194,151,165,255" name="line_color" type="QString"/>
              <Option value="solid" name="line_style" type="QString"/>
              <Option value="1" name="line_width" type="QString"/>
              <Option value="MM" name="line_width_unit" type="QString"/>
              <Option value="0" name="offset" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="offset_map_unit_scale" type="QString"/>
              <Option value="MM" name="offset_unit" type="QString"/>
              <Option value="0" name="ring_filter" type="QString"/>
              <Option value="0" name="trim_distance_end" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="trim_distance_end_map_unit_scale" type="QString"/>
              <Option value="MM" name="trim_distance_end_unit" type="QString"/>
              <Option value="0" name="trim_distance_start" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="trim_distance_start_map_unit_scale" type="QString"/>
              <Option value="MM" name="trim_distance_start_unit" type="QString"/>
              <Option value="0" name="tweak_dash_pattern_on_corners" type="QString"/>
              <Option value="1" name="use_custom_dash" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="width_map_unit_scale" type="QString"/>
            </Option>
            <prop v="0" k="align_dash_pattern"/>
            <prop v="square" k="capstyle"/>
            <prop v="5;10" k="customdash"/>
            <prop v="3x:0,0,0,0,0,0" k="customdash_map_unit_scale"/>
            <prop v="MM" k="customdash_unit"/>
            <prop v="0" k="dash_pattern_offset"/>
            <prop v="3x:0,0,0,0,0,0" k="dash_pattern_offset_map_unit_scale"/>
            <prop v="MM" k="dash_pattern_offset_unit"/>
            <prop v="0" k="draw_inside_polygon"/>
            <prop v="bevel" k="joinstyle"/>
            <prop v="194,151,165,255" k="line_color"/>
            <prop v="solid" k="line_style"/>
            <prop v="1" k="line_width"/>
            <prop v="MM" k="line_width_unit"/>
            <prop v="0" k="offset"/>
            <prop v="3x:0,0,0,0,0,0" k="offset_map_unit_scale"/>
            <prop v="MM" k="offset_unit"/>
            <prop v="0" k="ring_filter"/>
            <prop v="0" k="trim_distance_end"/>
            <prop v="3x:0,0,0,0,0,0" k="trim_distance_end_map_unit_scale"/>
            <prop v="MM" k="trim_distance_end_unit"/>
            <prop v="0" k="trim_distance_start"/>
            <prop v="3x:0,0,0,0,0,0" k="trim_distance_start_map_unit_scale"/>
            <prop v="MM" k="trim_distance_start_unit"/>
            <prop v="0" k="tweak_dash_pattern_on_corners"/>
            <prop v="1" k="use_custom_dash"/>
            <prop v="3x:0,0,0,0,0,0" k="width_map_unit_scale"/>
            <data_defined_properties>
              <Option type="Map">
                <Option value="" name="name" type="QString"/>
                <Option name="properties" type="Map">
                  <Option name="outlineColor" type="Map">
                    <Option value="true" name="active" type="bool"/>
                    <Option value="project_color('cinza-42_158-158-158_#9E9E9E')" name="expression" type="QString"/>
                    <Option value="3" name="type" type="int"/>
                  </Option>
                </Option>
                <Option value="collection" name="type" type="QString"/>
              </Option>
            </data_defined_properties>
          </layer>
          <layer enabled="1" locked="0" class="SimpleLine" pass="0">
            <Option type="Map">
              <Option value="0" name="align_dash_pattern" type="QString"/>
              <Option value="square" name="capstyle" type="QString"/>
              <Option value="3;12" name="customdash" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="customdash_map_unit_scale" type="QString"/>
              <Option value="MM" name="customdash_unit" type="QString"/>
              <Option value="0" name="dash_pattern_offset" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="dash_pattern_offset_map_unit_scale" type="QString"/>
              <Option value="MM" name="dash_pattern_offset_unit" type="QString"/>
              <Option value="0" name="draw_inside_polygon" type="QString"/>
              <Option value="bevel" name="joinstyle" type="QString"/>
              <Option value="0,0,0,255" name="line_color" type="QString"/>
              <Option value="solid" name="line_style" type="QString"/>
              <Option value="0.15" name="line_width" type="QString"/>
              <Option value="MM" name="line_width_unit" type="QString"/>
              <Option value="0" name="offset" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="offset_map_unit_scale" type="QString"/>
              <Option value="MM" name="offset_unit" type="QString"/>
              <Option value="0" name="ring_filter" type="QString"/>
              <Option value="0" name="trim_distance_end" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="trim_distance_end_map_unit_scale" type="QString"/>
              <Option value="MM" name="trim_distance_end_unit" type="QString"/>
              <Option value="0" name="trim_distance_start" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="trim_distance_start_map_unit_scale" type="QString"/>
              <Option value="MM" name="trim_distance_start_unit" type="QString"/>
              <Option value="0" name="tweak_dash_pattern_on_corners" type="QString"/>
              <Option value="1" name="use_custom_dash" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="width_map_unit_scale" type="QString"/>
            </Option>
            <prop v="0" k="align_dash_pattern"/>
            <prop v="square" k="capstyle"/>
            <prop v="3;12" k="customdash"/>
            <prop v="3x:0,0,0,0,0,0" k="customdash_map_unit_scale"/>
            <prop v="MM" k="customdash_unit"/>
            <prop v="0" k="dash_pattern_offset"/>
            <prop v="3x:0,0,0,0,0,0" k="dash_pattern_offset_map_unit_scale"/>
            <prop v="MM" k="dash_pattern_offset_unit"/>
            <prop v="0" k="draw_inside_polygon"/>
            <prop v="bevel" k="joinstyle"/>
            <prop v="0,0,0,255" k="line_color"/>
            <prop v="solid" k="line_style"/>
            <prop v="0.15" k="line_width"/>
            <prop v="MM" k="line_width_unit"/>
            <prop v="0" k="offset"/>
            <prop v="3x:0,0,0,0,0,0" k="offset_map_unit_scale"/>
            <prop v="MM" k="offset_unit"/>
            <prop v="0" k="ring_filter"/>
            <prop v="0" k="trim_distance_end"/>
            <prop v="3x:0,0,0,0,0,0" k="trim_distance_end_map_unit_scale"/>
            <prop v="MM" k="trim_distance_end_unit"/>
            <prop v="0" k="trim_distance_start"/>
            <prop v="3x:0,0,0,0,0,0" k="trim_distance_start_map_unit_scale"/>
            <prop v="MM" k="trim_distance_start_unit"/>
            <prop v="0" k="tweak_dash_pattern_on_corners"/>
            <prop v="1" k="use_custom_dash"/>
            <prop v="3x:0,0,0,0,0,0" k="width_map_unit_scale"/>
            <data_defined_properties>
              <Option type="Map">
                <Option value="" name="name" type="QString"/>
                <Option name="properties" type="Map">
                  <Option name="outlineColor" type="Map">
                    <Option value="true" name="active" type="bool"/>
                    <Option value="project_color('preto-0_0-0-0_#000000')" name="expression" type="QString"/>
                    <Option value="3" name="type" type="int"/>
                  </Option>
                </Option>
                <Option value="collection" name="type" type="QString"/>
              </Option>
            </data_defined_properties>
          </layer>
          <layer enabled="1" locked="0" class="MarkerLine" pass="0">
            <Option type="Map">
              <Option value="4" name="average_angle_length" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="average_angle_map_unit_scale" type="QString"/>
              <Option value="MM" name="average_angle_unit" type="QString"/>
              <Option value="15" name="interval" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="interval_map_unit_scale" type="QString"/>
              <Option value="MM" name="interval_unit" type="QString"/>
              <Option value="0" name="offset" type="QString"/>
              <Option value="4" name="offset_along_line" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="offset_along_line_map_unit_scale" type="QString"/>
              <Option value="MM" name="offset_along_line_unit" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="offset_map_unit_scale" type="QString"/>
              <Option value="MM" name="offset_unit" type="QString"/>
              <Option value="true" name="place_on_every_part" type="bool"/>
              <Option value="Interval" name="placements" type="QString"/>
              <Option value="0" name="ring_filter" type="QString"/>
              <Option value="1" name="rotate" type="QString"/>
            </Option>
            <prop v="4" k="average_angle_length"/>
            <prop v="3x:0,0,0,0,0,0" k="average_angle_map_unit_scale"/>
            <prop v="MM" k="average_angle_unit"/>
            <prop v="15" k="interval"/>
            <prop v="3x:0,0,0,0,0,0" k="interval_map_unit_scale"/>
            <prop v="MM" k="interval_unit"/>
            <prop v="0" k="offset"/>
            <prop v="4" k="offset_along_line"/>
            <prop v="3x:0,0,0,0,0,0" k="offset_along_line_map_unit_scale"/>
            <prop v="MM" k="offset_along_line_unit"/>
            <prop v="3x:0,0,0,0,0,0" k="offset_map_unit_scale"/>
            <prop v="MM" k="offset_unit"/>
            <prop v="true" k="place_on_every_part"/>
            <prop v="Interval" k="placements"/>
            <prop v="0" k="ring_filter"/>
            <prop v="1" k="rotate"/>
            <data_defined_properties>
              <Option type="Map">
                <Option value="" name="name" type="QString"/>
                <Option name="properties"/>
                <Option value="collection" name="type" type="QString"/>
              </Option>
            </data_defined_properties>
            <symbol force_rhr="0" name="@7@2" alpha="1" type="marker" clip_to_extent="1">
              <data_defined_properties>
                <Option type="Map">
                  <Option value="" name="name" type="QString"/>
                  <Option name="properties"/>
                  <Option value="collection" name="type" type="QString"/>
                </Option>
              </data_defined_properties>
              <layer enabled="1" locked="0" class="SimpleMarker" pass="0">
                <Option type="Map">
                  <Option value="0" name="angle" type="QString"/>
                  <Option value="square" name="cap_style" type="QString"/>
                  <Option value="0,0,0,255" name="color" type="QString"/>
                  <Option value="1" name="horizontal_anchor_point" type="QString"/>
                  <Option value="bevel" name="joinstyle" type="QString"/>
                  <Option value="circle" name="name" type="QString"/>
                  <Option value="0,0" name="offset" type="QString"/>
                  <Option value="3x:0,0,0,0,0,0" name="offset_map_unit_scale" type="QString"/>
                  <Option value="MM" name="offset_unit" type="QString"/>
                  <Option value="35,35,35,255" name="outline_color" type="QString"/>
                  <Option value="no" name="outline_style" type="QString"/>
                  <Option value="0" name="outline_width" type="QString"/>
                  <Option value="3x:0,0,0,0,0,0" name="outline_width_map_unit_scale" type="QString"/>
                  <Option value="MM" name="outline_width_unit" type="QString"/>
                  <Option value="diameter" name="scale_method" type="QString"/>
                  <Option value="0.25" name="size" type="QString"/>
                  <Option value="3x:0,0,0,0,0,0" name="size_map_unit_scale" type="QString"/>
                  <Option value="MM" name="size_unit" type="QString"/>
                  <Option value="1" name="vertical_anchor_point" type="QString"/>
                </Option>
                <prop v="0" k="angle"/>
                <prop v="square" k="cap_style"/>
                <prop v="0,0,0,255" k="color"/>
                <prop v="1" k="horizontal_anchor_point"/>
                <prop v="bevel" k="joinstyle"/>
                <prop v="circle" k="name"/>
                <prop v="0,0" k="offset"/>
                <prop v="3x:0,0,0,0,0,0" k="offset_map_unit_scale"/>
                <prop v="MM" k="offset_unit"/>
                <prop v="35,35,35,255" k="outline_color"/>
                <prop v="no" k="outline_style"/>
                <prop v="0" k="outline_width"/>
                <prop v="3x:0,0,0,0,0,0" k="outline_width_map_unit_scale"/>
                <prop v="MM" k="outline_width_unit"/>
                <prop v="diameter" k="scale_method"/>
                <prop v="0.25" k="size"/>
                <prop v="3x:0,0,0,0,0,0" k="size_map_unit_scale"/>
                <prop v="MM" k="size_unit"/>
                <prop v="1" k="vertical_anchor_point"/>
                <data_defined_properties>
                  <Option type="Map">
                    <Option value="" name="name" type="QString"/>
                    <Option name="properties" type="Map">
                      <Option name="fillColor" type="Map">
                        <Option value="true" name="active" type="bool"/>
                        <Option value="project_color('preto-0_0-0-0_#000000')" name="expression" type="QString"/>
                        <Option value="3" name="type" type="int"/>
                      </Option>
                      <Option name="outlineColor" type="Map">
                        <Option value="true" name="active" type="bool"/>
                        <Option value="project_color('preto-0_0-0-0_#000000')" name="expression" type="QString"/>
                        <Option value="3" name="type" type="int"/>
                      </Option>
                    </Option>
                    <Option value="collection" name="type" type="QString"/>
                  </Option>
                </data_defined_properties>
              </layer>
            </symbol>
          </layer>
        </symbol>
        <symbol force_rhr="0" name="8" alpha="1" type="line" clip_to_extent="1">
          <data_defined_properties>
            <Option type="Map">
              <Option value="" name="name" type="QString"/>
              <Option name="properties"/>
              <Option value="collection" name="type" type="QString"/>
            </Option>
          </data_defined_properties>
          <layer enabled="1" locked="0" class="SimpleLine" pass="0">
            <Option type="Map">
              <Option value="0" name="align_dash_pattern" type="QString"/>
              <Option value="square" name="capstyle" type="QString"/>
              <Option value="5;2" name="customdash" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="customdash_map_unit_scale" type="QString"/>
              <Option value="MM" name="customdash_unit" type="QString"/>
              <Option value="0" name="dash_pattern_offset" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="dash_pattern_offset_map_unit_scale" type="QString"/>
              <Option value="MM" name="dash_pattern_offset_unit" type="QString"/>
              <Option value="0" name="draw_inside_polygon" type="QString"/>
              <Option value="bevel" name="joinstyle" type="QString"/>
              <Option value="121,135,200,255" name="line_color" type="QString"/>
              <Option value="solid" name="line_style" type="QString"/>
              <Option value="1" name="line_width" type="QString"/>
              <Option value="MM" name="line_width_unit" type="QString"/>
              <Option value="0" name="offset" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="offset_map_unit_scale" type="QString"/>
              <Option value="MM" name="offset_unit" type="QString"/>
              <Option value="0" name="ring_filter" type="QString"/>
              <Option value="0" name="trim_distance_end" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="trim_distance_end_map_unit_scale" type="QString"/>
              <Option value="MM" name="trim_distance_end_unit" type="QString"/>
              <Option value="0" name="trim_distance_start" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="trim_distance_start_map_unit_scale" type="QString"/>
              <Option value="MM" name="trim_distance_start_unit" type="QString"/>
              <Option value="0" name="tweak_dash_pattern_on_corners" type="QString"/>
              <Option value="0" name="use_custom_dash" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="width_map_unit_scale" type="QString"/>
            </Option>
            <prop v="0" k="align_dash_pattern"/>
            <prop v="square" k="capstyle"/>
            <prop v="5;2" k="customdash"/>
            <prop v="3x:0,0,0,0,0,0" k="customdash_map_unit_scale"/>
            <prop v="MM" k="customdash_unit"/>
            <prop v="0" k="dash_pattern_offset"/>
            <prop v="3x:0,0,0,0,0,0" k="dash_pattern_offset_map_unit_scale"/>
            <prop v="MM" k="dash_pattern_offset_unit"/>
            <prop v="0" k="draw_inside_polygon"/>
            <prop v="bevel" k="joinstyle"/>
            <prop v="121,135,200,255" k="line_color"/>
            <prop v="solid" k="line_style"/>
            <prop v="1" k="line_width"/>
            <prop v="MM" k="line_width_unit"/>
            <prop v="0" k="offset"/>
            <prop v="3x:0,0,0,0,0,0" k="offset_map_unit_scale"/>
            <prop v="MM" k="offset_unit"/>
            <prop v="0" k="ring_filter"/>
            <prop v="0" k="trim_distance_end"/>
            <prop v="3x:0,0,0,0,0,0" k="trim_distance_end_map_unit_scale"/>
            <prop v="MM" k="trim_distance_end_unit"/>
            <prop v="0" k="trim_distance_start"/>
            <prop v="3x:0,0,0,0,0,0" k="trim_distance_start_map_unit_scale"/>
            <prop v="MM" k="trim_distance_start_unit"/>
            <prop v="0" k="tweak_dash_pattern_on_corners"/>
            <prop v="0" k="use_custom_dash"/>
            <prop v="3x:0,0,0,0,0,0" k="width_map_unit_scale"/>
            <data_defined_properties>
              <Option type="Map">
                <Option value="" name="name" type="QString"/>
                <Option name="properties" type="Map">
                  <Option name="outlineColor" type="Map">
                    <Option value="true" name="active" type="bool"/>
                    <Option value="project_color('cinza-42_158-158-158_#9E9E9E')" name="expression" type="QString"/>
                    <Option value="3" name="type" type="int"/>
                  </Option>
                </Option>
                <Option value="collection" name="type" type="QString"/>
              </Option>
            </data_defined_properties>
          </layer>
          <layer enabled="1" locked="0" class="SimpleLine" pass="0">
            <Option type="Map">
              <Option value="0" name="align_dash_pattern" type="QString"/>
              <Option value="square" name="capstyle" type="QString"/>
              <Option value="3;2" name="customdash" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="customdash_map_unit_scale" type="QString"/>
              <Option value="MM" name="customdash_unit" type="QString"/>
              <Option value="0" name="dash_pattern_offset" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="dash_pattern_offset_map_unit_scale" type="QString"/>
              <Option value="MM" name="dash_pattern_offset_unit" type="QString"/>
              <Option value="0" name="draw_inside_polygon" type="QString"/>
              <Option value="bevel" name="joinstyle" type="QString"/>
              <Option value="0,0,0,255" name="line_color" type="QString"/>
              <Option value="solid" name="line_style" type="QString"/>
              <Option value="0.15" name="line_width" type="QString"/>
              <Option value="MM" name="line_width_unit" type="QString"/>
              <Option value="0" name="offset" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="offset_map_unit_scale" type="QString"/>
              <Option value="MM" name="offset_unit" type="QString"/>
              <Option value="0" name="ring_filter" type="QString"/>
              <Option value="0" name="trim_distance_end" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="trim_distance_end_map_unit_scale" type="QString"/>
              <Option value="MM" name="trim_distance_end_unit" type="QString"/>
              <Option value="0" name="trim_distance_start" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="trim_distance_start_map_unit_scale" type="QString"/>
              <Option value="MM" name="trim_distance_start_unit" type="QString"/>
              <Option value="0" name="tweak_dash_pattern_on_corners" type="QString"/>
              <Option value="1" name="use_custom_dash" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="width_map_unit_scale" type="QString"/>
            </Option>
            <prop v="0" k="align_dash_pattern"/>
            <prop v="square" k="capstyle"/>
            <prop v="3;2" k="customdash"/>
            <prop v="3x:0,0,0,0,0,0" k="customdash_map_unit_scale"/>
            <prop v="MM" k="customdash_unit"/>
            <prop v="0" k="dash_pattern_offset"/>
            <prop v="3x:0,0,0,0,0,0" k="dash_pattern_offset_map_unit_scale"/>
            <prop v="MM" k="dash_pattern_offset_unit"/>
            <prop v="0" k="draw_inside_polygon"/>
            <prop v="bevel" k="joinstyle"/>
            <prop v="0,0,0,255" k="line_color"/>
            <prop v="solid" k="line_style"/>
            <prop v="0.15" k="line_width"/>
            <prop v="MM" k="line_width_unit"/>
            <prop v="0" k="offset"/>
            <prop v="3x:0,0,0,0,0,0" k="offset_map_unit_scale"/>
            <prop v="MM" k="offset_unit"/>
            <prop v="0" k="ring_filter"/>
            <prop v="0" k="trim_distance_end"/>
            <prop v="3x:0,0,0,0,0,0" k="trim_distance_end_map_unit_scale"/>
            <prop v="MM" k="trim_distance_end_unit"/>
            <prop v="0" k="trim_distance_start"/>
            <prop v="3x:0,0,0,0,0,0" k="trim_distance_start_map_unit_scale"/>
            <prop v="MM" k="trim_distance_start_unit"/>
            <prop v="0" k="tweak_dash_pattern_on_corners"/>
            <prop v="1" k="use_custom_dash"/>
            <prop v="3x:0,0,0,0,0,0" k="width_map_unit_scale"/>
            <data_defined_properties>
              <Option type="Map">
                <Option value="" name="name" type="QString"/>
                <Option name="properties" type="Map">
                  <Option name="outlineColor" type="Map">
                    <Option value="true" name="active" type="bool"/>
                    <Option value="project_color('preto-0_0-0-0_#000000')" name="expression" type="QString"/>
                    <Option value="3" name="type" type="int"/>
                  </Option>
                </Option>
                <Option value="collection" name="type" type="QString"/>
              </Option>
            </data_defined_properties>
          </layer>
          <layer enabled="1" locked="0" class="MarkerLine" pass="0">
            <Option type="Map">
              <Option value="4" name="average_angle_length" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="average_angle_map_unit_scale" type="QString"/>
              <Option value="MM" name="average_angle_unit" type="QString"/>
              <Option value="5" name="interval" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="interval_map_unit_scale" type="QString"/>
              <Option value="MM" name="interval_unit" type="QString"/>
              <Option value="0" name="offset" type="QString"/>
              <Option value="4" name="offset_along_line" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="offset_along_line_map_unit_scale" type="QString"/>
              <Option value="MM" name="offset_along_line_unit" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="offset_map_unit_scale" type="QString"/>
              <Option value="MM" name="offset_unit" type="QString"/>
              <Option value="false" name="place_on_every_part" type="bool"/>
              <Option value="Interval" name="placements" type="QString"/>
              <Option value="0" name="ring_filter" type="QString"/>
              <Option value="1" name="rotate" type="QString"/>
            </Option>
            <prop v="4" k="average_angle_length"/>
            <prop v="3x:0,0,0,0,0,0" k="average_angle_map_unit_scale"/>
            <prop v="MM" k="average_angle_unit"/>
            <prop v="5" k="interval"/>
            <prop v="3x:0,0,0,0,0,0" k="interval_map_unit_scale"/>
            <prop v="MM" k="interval_unit"/>
            <prop v="0" k="offset"/>
            <prop v="4" k="offset_along_line"/>
            <prop v="3x:0,0,0,0,0,0" k="offset_along_line_map_unit_scale"/>
            <prop v="MM" k="offset_along_line_unit"/>
            <prop v="3x:0,0,0,0,0,0" k="offset_map_unit_scale"/>
            <prop v="MM" k="offset_unit"/>
            <prop v="false" k="place_on_every_part"/>
            <prop v="Interval" k="placements"/>
            <prop v="0" k="ring_filter"/>
            <prop v="1" k="rotate"/>
            <data_defined_properties>
              <Option type="Map">
                <Option value="" name="name" type="QString"/>
                <Option name="properties"/>
                <Option value="collection" name="type" type="QString"/>
              </Option>
            </data_defined_properties>
            <symbol force_rhr="0" name="@8@2" alpha="1" type="marker" clip_to_extent="1">
              <data_defined_properties>
                <Option type="Map">
                  <Option value="" name="name" type="QString"/>
                  <Option name="properties"/>
                  <Option value="collection" name="type" type="QString"/>
                </Option>
              </data_defined_properties>
              <layer enabled="1" locked="0" class="SimpleMarker" pass="0">
                <Option type="Map">
                  <Option value="0" name="angle" type="QString"/>
                  <Option value="square" name="cap_style" type="QString"/>
                  <Option value="0,0,0,255" name="color" type="QString"/>
                  <Option value="1" name="horizontal_anchor_point" type="QString"/>
                  <Option value="bevel" name="joinstyle" type="QString"/>
                  <Option value="circle" name="name" type="QString"/>
                  <Option value="0,0" name="offset" type="QString"/>
                  <Option value="3x:0,0,0,0,0,0" name="offset_map_unit_scale" type="QString"/>
                  <Option value="MM" name="offset_unit" type="QString"/>
                  <Option value="35,35,35,255" name="outline_color" type="QString"/>
                  <Option value="no" name="outline_style" type="QString"/>
                  <Option value="0" name="outline_width" type="QString"/>
                  <Option value="3x:0,0,0,0,0,0" name="outline_width_map_unit_scale" type="QString"/>
                  <Option value="MM" name="outline_width_unit" type="QString"/>
                  <Option value="diameter" name="scale_method" type="QString"/>
                  <Option value="0.25" name="size" type="QString"/>
                  <Option value="3x:0,0,0,0,0,0" name="size_map_unit_scale" type="QString"/>
                  <Option value="MM" name="size_unit" type="QString"/>
                  <Option value="1" name="vertical_anchor_point" type="QString"/>
                </Option>
                <prop v="0" k="angle"/>
                <prop v="square" k="cap_style"/>
                <prop v="0,0,0,255" k="color"/>
                <prop v="1" k="horizontal_anchor_point"/>
                <prop v="bevel" k="joinstyle"/>
                <prop v="circle" k="name"/>
                <prop v="0,0" k="offset"/>
                <prop v="3x:0,0,0,0,0,0" k="offset_map_unit_scale"/>
                <prop v="MM" k="offset_unit"/>
                <prop v="35,35,35,255" k="outline_color"/>
                <prop v="no" k="outline_style"/>
                <prop v="0" k="outline_width"/>
                <prop v="3x:0,0,0,0,0,0" k="outline_width_map_unit_scale"/>
                <prop v="MM" k="outline_width_unit"/>
                <prop v="diameter" k="scale_method"/>
                <prop v="0.25" k="size"/>
                <prop v="3x:0,0,0,0,0,0" k="size_map_unit_scale"/>
                <prop v="MM" k="size_unit"/>
                <prop v="1" k="vertical_anchor_point"/>
                <data_defined_properties>
                  <Option type="Map">
                    <Option value="" name="name" type="QString"/>
                    <Option name="properties" type="Map">
                      <Option name="fillColor" type="Map">
                        <Option value="true" name="active" type="bool"/>
                        <Option value="project_color('preto-0_0-0-0_#000000')" name="expression" type="QString"/>
                        <Option value="3" name="type" type="int"/>
                      </Option>
                      <Option name="outlineColor" type="Map">
                        <Option value="true" name="active" type="bool"/>
                        <Option value="project_color('preto-0_0-0-0_#000000')" name="expression" type="QString"/>
                        <Option value="3" name="type" type="int"/>
                      </Option>
                    </Option>
                    <Option value="collection" name="type" type="QString"/>
                  </Option>
                </data_defined_properties>
              </layer>
            </symbol>
          </layer>
        </symbol>
        <symbol force_rhr="0" name="9" alpha="1" type="line" clip_to_extent="1">
          <data_defined_properties>
            <Option type="Map">
              <Option value="" name="name" type="QString"/>
              <Option name="properties"/>
              <Option value="collection" name="type" type="QString"/>
            </Option>
          </data_defined_properties>
          <layer enabled="1" locked="0" class="SimpleLine" pass="0">
            <Option type="Map">
              <Option value="0" name="align_dash_pattern" type="QString"/>
              <Option value="square" name="capstyle" type="QString"/>
              <Option value="5;10" name="customdash" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="customdash_map_unit_scale" type="QString"/>
              <Option value="MM" name="customdash_unit" type="QString"/>
              <Option value="0" name="dash_pattern_offset" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="dash_pattern_offset_map_unit_scale" type="QString"/>
              <Option value="MM" name="dash_pattern_offset_unit" type="QString"/>
              <Option value="0" name="draw_inside_polygon" type="QString"/>
              <Option value="bevel" name="joinstyle" type="QString"/>
              <Option value="121,135,200,255" name="line_color" type="QString"/>
              <Option value="solid" name="line_style" type="QString"/>
              <Option value="1" name="line_width" type="QString"/>
              <Option value="MM" name="line_width_unit" type="QString"/>
              <Option value="0" name="offset" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="offset_map_unit_scale" type="QString"/>
              <Option value="MM" name="offset_unit" type="QString"/>
              <Option value="0" name="ring_filter" type="QString"/>
              <Option value="0" name="trim_distance_end" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="trim_distance_end_map_unit_scale" type="QString"/>
              <Option value="MM" name="trim_distance_end_unit" type="QString"/>
              <Option value="0" name="trim_distance_start" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="trim_distance_start_map_unit_scale" type="QString"/>
              <Option value="MM" name="trim_distance_start_unit" type="QString"/>
              <Option value="0" name="tweak_dash_pattern_on_corners" type="QString"/>
              <Option value="1" name="use_custom_dash" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="width_map_unit_scale" type="QString"/>
            </Option>
            <prop v="0" k="align_dash_pattern"/>
            <prop v="square" k="capstyle"/>
            <prop v="5;10" k="customdash"/>
            <prop v="3x:0,0,0,0,0,0" k="customdash_map_unit_scale"/>
            <prop v="MM" k="customdash_unit"/>
            <prop v="0" k="dash_pattern_offset"/>
            <prop v="3x:0,0,0,0,0,0" k="dash_pattern_offset_map_unit_scale"/>
            <prop v="MM" k="dash_pattern_offset_unit"/>
            <prop v="0" k="draw_inside_polygon"/>
            <prop v="bevel" k="joinstyle"/>
            <prop v="121,135,200,255" k="line_color"/>
            <prop v="solid" k="line_style"/>
            <prop v="1" k="line_width"/>
            <prop v="MM" k="line_width_unit"/>
            <prop v="0" k="offset"/>
            <prop v="3x:0,0,0,0,0,0" k="offset_map_unit_scale"/>
            <prop v="MM" k="offset_unit"/>
            <prop v="0" k="ring_filter"/>
            <prop v="0" k="trim_distance_end"/>
            <prop v="3x:0,0,0,0,0,0" k="trim_distance_end_map_unit_scale"/>
            <prop v="MM" k="trim_distance_end_unit"/>
            <prop v="0" k="trim_distance_start"/>
            <prop v="3x:0,0,0,0,0,0" k="trim_distance_start_map_unit_scale"/>
            <prop v="MM" k="trim_distance_start_unit"/>
            <prop v="0" k="tweak_dash_pattern_on_corners"/>
            <prop v="1" k="use_custom_dash"/>
            <prop v="3x:0,0,0,0,0,0" k="width_map_unit_scale"/>
            <data_defined_properties>
              <Option type="Map">
                <Option value="" name="name" type="QString"/>
                <Option name="properties" type="Map">
                  <Option name="outlineColor" type="Map">
                    <Option value="true" name="active" type="bool"/>
                    <Option value="project_color('cinza-42_158-158-158_#9E9E9E')" name="expression" type="QString"/>
                    <Option value="3" name="type" type="int"/>
                  </Option>
                </Option>
                <Option value="collection" name="type" type="QString"/>
              </Option>
            </data_defined_properties>
          </layer>
          <layer enabled="1" locked="0" class="SimpleLine" pass="0">
            <Option type="Map">
              <Option value="0" name="align_dash_pattern" type="QString"/>
              <Option value="square" name="capstyle" type="QString"/>
              <Option value="3;12" name="customdash" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="customdash_map_unit_scale" type="QString"/>
              <Option value="MM" name="customdash_unit" type="QString"/>
              <Option value="0" name="dash_pattern_offset" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="dash_pattern_offset_map_unit_scale" type="QString"/>
              <Option value="MM" name="dash_pattern_offset_unit" type="QString"/>
              <Option value="0" name="draw_inside_polygon" type="QString"/>
              <Option value="bevel" name="joinstyle" type="QString"/>
              <Option value="0,0,0,255" name="line_color" type="QString"/>
              <Option value="solid" name="line_style" type="QString"/>
              <Option value="0.15" name="line_width" type="QString"/>
              <Option value="MM" name="line_width_unit" type="QString"/>
              <Option value="0" name="offset" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="offset_map_unit_scale" type="QString"/>
              <Option value="MM" name="offset_unit" type="QString"/>
              <Option value="0" name="ring_filter" type="QString"/>
              <Option value="0" name="trim_distance_end" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="trim_distance_end_map_unit_scale" type="QString"/>
              <Option value="MM" name="trim_distance_end_unit" type="QString"/>
              <Option value="0" name="trim_distance_start" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="trim_distance_start_map_unit_scale" type="QString"/>
              <Option value="MM" name="trim_distance_start_unit" type="QString"/>
              <Option value="0" name="tweak_dash_pattern_on_corners" type="QString"/>
              <Option value="1" name="use_custom_dash" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="width_map_unit_scale" type="QString"/>
            </Option>
            <prop v="0" k="align_dash_pattern"/>
            <prop v="square" k="capstyle"/>
            <prop v="3;12" k="customdash"/>
            <prop v="3x:0,0,0,0,0,0" k="customdash_map_unit_scale"/>
            <prop v="MM" k="customdash_unit"/>
            <prop v="0" k="dash_pattern_offset"/>
            <prop v="3x:0,0,0,0,0,0" k="dash_pattern_offset_map_unit_scale"/>
            <prop v="MM" k="dash_pattern_offset_unit"/>
            <prop v="0" k="draw_inside_polygon"/>
            <prop v="bevel" k="joinstyle"/>
            <prop v="0,0,0,255" k="line_color"/>
            <prop v="solid" k="line_style"/>
            <prop v="0.15" k="line_width"/>
            <prop v="MM" k="line_width_unit"/>
            <prop v="0" k="offset"/>
            <prop v="3x:0,0,0,0,0,0" k="offset_map_unit_scale"/>
            <prop v="MM" k="offset_unit"/>
            <prop v="0" k="ring_filter"/>
            <prop v="0" k="trim_distance_end"/>
            <prop v="3x:0,0,0,0,0,0" k="trim_distance_end_map_unit_scale"/>
            <prop v="MM" k="trim_distance_end_unit"/>
            <prop v="0" k="trim_distance_start"/>
            <prop v="3x:0,0,0,0,0,0" k="trim_distance_start_map_unit_scale"/>
            <prop v="MM" k="trim_distance_start_unit"/>
            <prop v="0" k="tweak_dash_pattern_on_corners"/>
            <prop v="1" k="use_custom_dash"/>
            <prop v="3x:0,0,0,0,0,0" k="width_map_unit_scale"/>
            <data_defined_properties>
              <Option type="Map">
                <Option value="" name="name" type="QString"/>
                <Option name="properties" type="Map">
                  <Option name="outlineColor" type="Map">
                    <Option value="true" name="active" type="bool"/>
                    <Option value="project_color('preto-0_0-0-0_#000000')" name="expression" type="QString"/>
                    <Option value="3" name="type" type="int"/>
                  </Option>
                </Option>
                <Option value="collection" name="type" type="QString"/>
              </Option>
            </data_defined_properties>
          </layer>
          <layer enabled="1" locked="0" class="MarkerLine" pass="0">
            <Option type="Map">
              <Option value="4" name="average_angle_length" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="average_angle_map_unit_scale" type="QString"/>
              <Option value="MM" name="average_angle_unit" type="QString"/>
              <Option value="15" name="interval" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="interval_map_unit_scale" type="QString"/>
              <Option value="MM" name="interval_unit" type="QString"/>
              <Option value="0" name="offset" type="QString"/>
              <Option value="4" name="offset_along_line" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="offset_along_line_map_unit_scale" type="QString"/>
              <Option value="MM" name="offset_along_line_unit" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="offset_map_unit_scale" type="QString"/>
              <Option value="MM" name="offset_unit" type="QString"/>
              <Option value="true" name="place_on_every_part" type="bool"/>
              <Option value="Interval" name="placements" type="QString"/>
              <Option value="0" name="ring_filter" type="QString"/>
              <Option value="1" name="rotate" type="QString"/>
            </Option>
            <prop v="4" k="average_angle_length"/>
            <prop v="3x:0,0,0,0,0,0" k="average_angle_map_unit_scale"/>
            <prop v="MM" k="average_angle_unit"/>
            <prop v="15" k="interval"/>
            <prop v="3x:0,0,0,0,0,0" k="interval_map_unit_scale"/>
            <prop v="MM" k="interval_unit"/>
            <prop v="0" k="offset"/>
            <prop v="4" k="offset_along_line"/>
            <prop v="3x:0,0,0,0,0,0" k="offset_along_line_map_unit_scale"/>
            <prop v="MM" k="offset_along_line_unit"/>
            <prop v="3x:0,0,0,0,0,0" k="offset_map_unit_scale"/>
            <prop v="MM" k="offset_unit"/>
            <prop v="true" k="place_on_every_part"/>
            <prop v="Interval" k="placements"/>
            <prop v="0" k="ring_filter"/>
            <prop v="1" k="rotate"/>
            <data_defined_properties>
              <Option type="Map">
                <Option value="" name="name" type="QString"/>
                <Option name="properties"/>
                <Option value="collection" name="type" type="QString"/>
              </Option>
            </data_defined_properties>
            <symbol force_rhr="0" name="@9@2" alpha="1" type="marker" clip_to_extent="1">
              <data_defined_properties>
                <Option type="Map">
                  <Option value="" name="name" type="QString"/>
                  <Option name="properties"/>
                  <Option value="collection" name="type" type="QString"/>
                </Option>
              </data_defined_properties>
              <layer enabled="1" locked="0" class="SimpleMarker" pass="0">
                <Option type="Map">
                  <Option value="0" name="angle" type="QString"/>
                  <Option value="square" name="cap_style" type="QString"/>
                  <Option value="0,0,0,255" name="color" type="QString"/>
                  <Option value="1" name="horizontal_anchor_point" type="QString"/>
                  <Option value="bevel" name="joinstyle" type="QString"/>
                  <Option value="circle" name="name" type="QString"/>
                  <Option value="0,0" name="offset" type="QString"/>
                  <Option value="3x:0,0,0,0,0,0" name="offset_map_unit_scale" type="QString"/>
                  <Option value="MM" name="offset_unit" type="QString"/>
                  <Option value="35,35,35,255" name="outline_color" type="QString"/>
                  <Option value="no" name="outline_style" type="QString"/>
                  <Option value="0" name="outline_width" type="QString"/>
                  <Option value="3x:0,0,0,0,0,0" name="outline_width_map_unit_scale" type="QString"/>
                  <Option value="MM" name="outline_width_unit" type="QString"/>
                  <Option value="diameter" name="scale_method" type="QString"/>
                  <Option value="0.25" name="size" type="QString"/>
                  <Option value="3x:0,0,0,0,0,0" name="size_map_unit_scale" type="QString"/>
                  <Option value="MM" name="size_unit" type="QString"/>
                  <Option value="1" name="vertical_anchor_point" type="QString"/>
                </Option>
                <prop v="0" k="angle"/>
                <prop v="square" k="cap_style"/>
                <prop v="0,0,0,255" k="color"/>
                <prop v="1" k="horizontal_anchor_point"/>
                <prop v="bevel" k="joinstyle"/>
                <prop v="circle" k="name"/>
                <prop v="0,0" k="offset"/>
                <prop v="3x:0,0,0,0,0,0" k="offset_map_unit_scale"/>
                <prop v="MM" k="offset_unit"/>
                <prop v="35,35,35,255" k="outline_color"/>
                <prop v="no" k="outline_style"/>
                <prop v="0" k="outline_width"/>
                <prop v="3x:0,0,0,0,0,0" k="outline_width_map_unit_scale"/>
                <prop v="MM" k="outline_width_unit"/>
                <prop v="diameter" k="scale_method"/>
                <prop v="0.25" k="size"/>
                <prop v="3x:0,0,0,0,0,0" k="size_map_unit_scale"/>
                <prop v="MM" k="size_unit"/>
                <prop v="1" k="vertical_anchor_point"/>
                <data_defined_properties>
                  <Option type="Map">
                    <Option value="" name="name" type="QString"/>
                    <Option name="properties" type="Map">
                      <Option name="fillColor" type="Map">
                        <Option value="true" name="active" type="bool"/>
                        <Option value="project_color('preto-0_0-0-0_#000000')" name="expression" type="QString"/>
                        <Option value="3" name="type" type="int"/>
                      </Option>
                      <Option name="outlineColor" type="Map">
                        <Option value="true" name="active" type="bool"/>
                        <Option value="project_color('preto-0_0-0-0_#000000')" name="expression" type="QString"/>
                        <Option value="3" name="type" type="int"/>
                      </Option>
                    </Option>
                    <Option value="collection" name="type" type="QString"/>
                  </Option>
                </data_defined_properties>
              </layer>
            </symbol>
          </layer>
        </symbol>
        <symbol force_rhr="0" name="10" alpha="0.3" type="line" clip_to_extent="1">
          <data_defined_properties>
            <Option type="Map">
              <Option value="" name="name" type="QString"/>
              <Option name="properties"/>
              <Option value="collection" name="type" type="QString"/>
            </Option>
          </data_defined_properties>
          <layer enabled="1" locked="0" class="SimpleLine" pass="0">
            <Option type="Map">
              <Option value="0" name="align_dash_pattern" type="QString"/>
              <Option value="square" name="capstyle" type="QString"/>
              <Option value="5;2" name="customdash" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="customdash_map_unit_scale" type="QString"/>
              <Option value="MM" name="customdash_unit" type="QString"/>
              <Option value="0" name="dash_pattern_offset" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="dash_pattern_offset_map_unit_scale" type="QString"/>
              <Option value="MM" name="dash_pattern_offset_unit" type="QString"/>
              <Option value="0" name="draw_inside_polygon" type="QString"/>
              <Option value="bevel" name="joinstyle" type="QString"/>
              <Option value="254,0,254,255" name="line_color" type="QString"/>
              <Option value="solid" name="line_style" type="QString"/>
              <Option value="1" name="line_width" type="QString"/>
              <Option value="MM" name="line_width_unit" type="QString"/>
              <Option value="0" name="offset" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="offset_map_unit_scale" type="QString"/>
              <Option value="MM" name="offset_unit" type="QString"/>
              <Option value="0" name="ring_filter" type="QString"/>
              <Option value="0" name="trim_distance_end" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="trim_distance_end_map_unit_scale" type="QString"/>
              <Option value="MM" name="trim_distance_end_unit" type="QString"/>
              <Option value="0" name="trim_distance_start" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="trim_distance_start_map_unit_scale" type="QString"/>
              <Option value="MM" name="trim_distance_start_unit" type="QString"/>
              <Option value="0" name="tweak_dash_pattern_on_corners" type="QString"/>
              <Option value="0" name="use_custom_dash" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="width_map_unit_scale" type="QString"/>
            </Option>
            <prop v="0" k="align_dash_pattern"/>
            <prop v="square" k="capstyle"/>
            <prop v="5;2" k="customdash"/>
            <prop v="3x:0,0,0,0,0,0" k="customdash_map_unit_scale"/>
            <prop v="MM" k="customdash_unit"/>
            <prop v="0" k="dash_pattern_offset"/>
            <prop v="3x:0,0,0,0,0,0" k="dash_pattern_offset_map_unit_scale"/>
            <prop v="MM" k="dash_pattern_offset_unit"/>
            <prop v="0" k="draw_inside_polygon"/>
            <prop v="bevel" k="joinstyle"/>
            <prop v="254,0,254,255" k="line_color"/>
            <prop v="solid" k="line_style"/>
            <prop v="1" k="line_width"/>
            <prop v="MM" k="line_width_unit"/>
            <prop v="0" k="offset"/>
            <prop v="3x:0,0,0,0,0,0" k="offset_map_unit_scale"/>
            <prop v="MM" k="offset_unit"/>
            <prop v="0" k="ring_filter"/>
            <prop v="0" k="trim_distance_end"/>
            <prop v="3x:0,0,0,0,0,0" k="trim_distance_end_map_unit_scale"/>
            <prop v="MM" k="trim_distance_end_unit"/>
            <prop v="0" k="trim_distance_start"/>
            <prop v="3x:0,0,0,0,0,0" k="trim_distance_start_map_unit_scale"/>
            <prop v="MM" k="trim_distance_start_unit"/>
            <prop v="0" k="tweak_dash_pattern_on_corners"/>
            <prop v="0" k="use_custom_dash"/>
            <prop v="3x:0,0,0,0,0,0" k="width_map_unit_scale"/>
            <data_defined_properties>
              <Option type="Map">
                <Option value="" name="name" type="QString"/>
                <Option name="properties" type="Map">
                  <Option name="outlineColor" type="Map">
                    <Option value="false" name="active" type="bool"/>
                    <Option value="1" name="type" type="int"/>
                    <Option value="" name="val" type="QString"/>
                  </Option>
                </Option>
                <Option value="collection" name="type" type="QString"/>
              </Option>
            </data_defined_properties>
          </layer>
          <layer enabled="1" locked="0" class="SimpleLine" pass="0">
            <Option type="Map">
              <Option value="0" name="align_dash_pattern" type="QString"/>
              <Option value="square" name="capstyle" type="QString"/>
              <Option value="3;2" name="customdash" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="customdash_map_unit_scale" type="QString"/>
              <Option value="MM" name="customdash_unit" type="QString"/>
              <Option value="0" name="dash_pattern_offset" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="dash_pattern_offset_map_unit_scale" type="QString"/>
              <Option value="MM" name="dash_pattern_offset_unit" type="QString"/>
              <Option value="0" name="draw_inside_polygon" type="QString"/>
              <Option value="bevel" name="joinstyle" type="QString"/>
              <Option value="131,194,164,255" name="line_color" type="QString"/>
              <Option value="solid" name="line_style" type="QString"/>
              <Option value="0.15" name="line_width" type="QString"/>
              <Option value="MM" name="line_width_unit" type="QString"/>
              <Option value="0" name="offset" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="offset_map_unit_scale" type="QString"/>
              <Option value="MM" name="offset_unit" type="QString"/>
              <Option value="0" name="ring_filter" type="QString"/>
              <Option value="0" name="trim_distance_end" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="trim_distance_end_map_unit_scale" type="QString"/>
              <Option value="MM" name="trim_distance_end_unit" type="QString"/>
              <Option value="0" name="trim_distance_start" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="trim_distance_start_map_unit_scale" type="QString"/>
              <Option value="MM" name="trim_distance_start_unit" type="QString"/>
              <Option value="0" name="tweak_dash_pattern_on_corners" type="QString"/>
              <Option value="1" name="use_custom_dash" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="width_map_unit_scale" type="QString"/>
            </Option>
            <prop v="0" k="align_dash_pattern"/>
            <prop v="square" k="capstyle"/>
            <prop v="3;2" k="customdash"/>
            <prop v="3x:0,0,0,0,0,0" k="customdash_map_unit_scale"/>
            <prop v="MM" k="customdash_unit"/>
            <prop v="0" k="dash_pattern_offset"/>
            <prop v="3x:0,0,0,0,0,0" k="dash_pattern_offset_map_unit_scale"/>
            <prop v="MM" k="dash_pattern_offset_unit"/>
            <prop v="0" k="draw_inside_polygon"/>
            <prop v="bevel" k="joinstyle"/>
            <prop v="131,194,164,255" k="line_color"/>
            <prop v="solid" k="line_style"/>
            <prop v="0.15" k="line_width"/>
            <prop v="MM" k="line_width_unit"/>
            <prop v="0" k="offset"/>
            <prop v="3x:0,0,0,0,0,0" k="offset_map_unit_scale"/>
            <prop v="MM" k="offset_unit"/>
            <prop v="0" k="ring_filter"/>
            <prop v="0" k="trim_distance_end"/>
            <prop v="3x:0,0,0,0,0,0" k="trim_distance_end_map_unit_scale"/>
            <prop v="MM" k="trim_distance_end_unit"/>
            <prop v="0" k="trim_distance_start"/>
            <prop v="3x:0,0,0,0,0,0" k="trim_distance_start_map_unit_scale"/>
            <prop v="MM" k="trim_distance_start_unit"/>
            <prop v="0" k="tweak_dash_pattern_on_corners"/>
            <prop v="1" k="use_custom_dash"/>
            <prop v="3x:0,0,0,0,0,0" k="width_map_unit_scale"/>
            <data_defined_properties>
              <Option type="Map">
                <Option value="" name="name" type="QString"/>
                <Option name="properties" type="Map">
                  <Option name="outlineColor" type="Map">
                    <Option value="true" name="active" type="bool"/>
                    <Option value="project_color('verde346-100_23-158-106_#179E6A')" name="expression" type="QString"/>
                    <Option value="3" name="type" type="int"/>
                  </Option>
                </Option>
                <Option value="collection" name="type" type="QString"/>
              </Option>
            </data_defined_properties>
          </layer>
          <layer enabled="1" locked="0" class="MarkerLine" pass="0">
            <Option type="Map">
              <Option value="4" name="average_angle_length" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="average_angle_map_unit_scale" type="QString"/>
              <Option value="MM" name="average_angle_unit" type="QString"/>
              <Option value="5" name="interval" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="interval_map_unit_scale" type="QString"/>
              <Option value="MM" name="interval_unit" type="QString"/>
              <Option value="0" name="offset" type="QString"/>
              <Option value="4" name="offset_along_line" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="offset_along_line_map_unit_scale" type="QString"/>
              <Option value="MM" name="offset_along_line_unit" type="QString"/>
              <Option value="3x:0,0,0,0,0,0" name="offset_map_unit_scale" type="QString"/>
              <Option value="MM" name="offset_unit" type="QString"/>
              <Option value="true" name="place_on_every_part" type="bool"/>
              <Option value="Interval" name="placements" type="QString"/>
              <Option value="0" name="ring_filter" type="QString"/>
              <Option value="1" name="rotate" type="QString"/>
            </Option>
            <prop v="4" k="average_angle_length"/>
            <prop v="3x:0,0,0,0,0,0" k="average_angle_map_unit_scale"/>
            <prop v="MM" k="average_angle_unit"/>
            <prop v="5" k="interval"/>
            <prop v="3x:0,0,0,0,0,0" k="interval_map_unit_scale"/>
            <prop v="MM" k="interval_unit"/>
            <prop v="0" k="offset"/>
            <prop v="4" k="offset_along_line"/>
            <prop v="3x:0,0,0,0,0,0" k="offset_along_line_map_unit_scale"/>
            <prop v="MM" k="offset_along_line_unit"/>
            <prop v="3x:0,0,0,0,0,0" k="offset_map_unit_scale"/>
            <prop v="MM" k="offset_unit"/>
            <prop v="true" k="place_on_every_part"/>
            <prop v="Interval" k="placements"/>
            <prop v="0" k="ring_filter"/>
            <prop v="1" k="rotate"/>
            <data_defined_properties>
              <Option type="Map">
                <Option value="" name="name" type="QString"/>
                <Option name="properties"/>
                <Option value="collection" name="type" type="QString"/>
              </Option>
            </data_defined_properties>
            <symbol force_rhr="0" name="@10@2" alpha="1" type="marker" clip_to_extent="1">
              <data_defined_properties>
                <Option type="Map">
                  <Option value="" name="name" type="QString"/>
                  <Option name="properties"/>
                  <Option value="collection" name="type" type="QString"/>
                </Option>
              </data_defined_properties>
              <layer enabled="1" locked="0" class="SimpleMarker" pass="0">
                <Option type="Map">
                  <Option value="0" name="angle" type="QString"/>
                  <Option value="square" name="cap_style" type="QString"/>
                  <Option value="0,0,0,255" name="color" type="QString"/>
                  <Option value="1" name="horizontal_anchor_point" type="QString"/>
                  <Option value="bevel" name="joinstyle" type="QString"/>
                  <Option value="circle" name="name" type="QString"/>
                  <Option value="0,0" name="offset" type="QString"/>
                  <Option value="3x:0,0,0,0,0,0" name="offset_map_unit_scale" type="QString"/>
                  <Option value="MM" name="offset_unit" type="QString"/>
                  <Option value="35,35,35,255" name="outline_color" type="QString"/>
                  <Option value="no" name="outline_style" type="QString"/>
                  <Option value="0" name="outline_width" type="QString"/>
                  <Option value="3x:0,0,0,0,0,0" name="outline_width_map_unit_scale" type="QString"/>
                  <Option value="MM" name="outline_width_unit" type="QString"/>
                  <Option value="diameter" name="scale_method" type="QString"/>
                  <Option value="0.25" name="size" type="QString"/>
                  <Option value="3x:0,0,0,0,0,0" name="size_map_unit_scale" type="QString"/>
                  <Option value="MM" name="size_unit" type="QString"/>
                  <Option value="1" name="vertical_anchor_point" type="QString"/>
                </Option>
                <prop v="0" k="angle"/>
                <prop v="square" k="cap_style"/>
                <prop v="0,0,0,255" k="color"/>
                <prop v="1" k="horizontal_anchor_point"/>
                <prop v="bevel" k="joinstyle"/>
                <prop v="circle" k="name"/>
                <prop v="0,0" k="offset"/>
                <prop v="3x:0,0,0,0,0,0" k="offset_map_unit_scale"/>
                <prop v="MM" k="offset_unit"/>
                <prop v="35,35,35,255" k="outline_color"/>
                <prop v="no" k="outline_style"/>
                <prop v="0" k="outline_width"/>
                <prop v="3x:0,0,0,0,0,0" k="outline_width_map_unit_scale"/>
                <prop v="MM" k="outline_width_unit"/>
                <prop v="diameter" k="scale_method"/>
                <prop v="0.25" k="size"/>
                <prop v="3x:0,0,0,0,0,0" k="size_map_unit_scale"/>
                <prop v="MM" k="size_unit"/>
                <prop v="1" k="vertical_anchor_point"/>
                <data_defined_properties>
                  <Option type="Map">
                    <Option value="" name="name" type="QString"/>
                    <Option name="properties" type="Map">
                      <Option name="fillColor" type="Map">
                        <Option value="true" name="active" type="bool"/>
                        <Option value="project_color('verde346-100_23-158-106_#179E6A')" name="expression" type="QString"/>
                        <Option value="3" name="type" type="int"/>
                      </Option>
                      <Option name="outlineColor" type="Map">
                        <Option value="true" name="active" type="bool"/>
                        <Option value="project_color('verde346-100_23-158-106_#179E6A')" name="expression" type="QString"/>
                        <Option value="3" name="type" type="int"/>
                      </Option>
                    </Option>
                    <Option value="collection" name="type" type="QString"/>
                  </Option>
                </data_defined_properties>
              </layer>
            </symbol>
          </layer>
        </symbol>
      </symbols>
    </renderer-v2>
  </renderer-v2>
  <labeling type="rule-based">
    <rules key="{befae010-80d3-421d-8c27-3201b48716a6}">
      <rule filter="&quot;geometria_aproximada&quot; = 1 and  &quot;exibir_rotulo_aproximado&quot; = 1 and visivel = 1" description="Texto aproximado" key="{b8ad5146-0309-4d82-9517-580bb9151648}">
        <settings calloutType="simple">
          <text-style fieldName="'(APROXIMADO)'" legendString="Aa" fontFamily="Noto Sans" textColor="255,255,255,255" isExpression="1" fontWordSpacing="0" useSubstitutions="0" textOpacity="1" fontKerning="1" fontSizeUnit="Point" previewBkgrdColor="255,255,255,255" fontWeight="50" fontSize="6" textOrientation="horizontal" fontStrikeout="0" blendMode="0" fontSizeMapUnitScale="3x:0,0,0,0,0,0" namedStyle="Condensed" fontUnderline="0" allowHtml="0" capitalization="1" fontLetterSpacing="0" fontItalic="0" multilineHeight="1">
            <families/>
            <text-buffer bufferJoinStyle="128" bufferSize="1" bufferSizeMapUnitScale="3x:0,0,0,0,0,0" bufferDraw="1" bufferBlendMode="0" bufferColor="0,0,0,255" bufferOpacity="1" bufferSizeUnits="Point" bufferNoFill="1"/>
            <text-mask maskSizeUnits="MM" maskSizeMapUnitScale="3x:0,0,0,0,0,0" maskedSymbolLayers="auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},1,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},2,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},3,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},4,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},5,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},6,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},7,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},8,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},9,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},10,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},11,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},12,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},13,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},14,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},15,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},16,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},17,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},18,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},19,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},20,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},21,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},22,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},23,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},24,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},25,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},26,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},27,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},28,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},29,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},30,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},31,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},32,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},33,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},34,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},35,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},36,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},37,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},38,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},39,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},40,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},41,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},42,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},43,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},44,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},45,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},46,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},47,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},48,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},49,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},50,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},51,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},52,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},53,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},54,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},55,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},56,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},57,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},58,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},59,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},60,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},61,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},62,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},63,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},64,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},65,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},66,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},67,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},68,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},69,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},70,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},71,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},72,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},73,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},74,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},75,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},76,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},77,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},78,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},79,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},80,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},81,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},82,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},83,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},84,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},85,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},86,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},87,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},88,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},89,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},90,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},91,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},92,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},93,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},94,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},95,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},96,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},97,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},98,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},99,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},100,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},101,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},102,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},103,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},104,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},105,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},106,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},107,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},108,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},109,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},110,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},111,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},112,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},113,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},114,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},115,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},116,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},117,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},118,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},119,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},120,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},121,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},122,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},123,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},124,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},125,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},126,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},127,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},128,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},129,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},130,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},131,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},132,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},133,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},134,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},135,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},136,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},137,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},138,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},139,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},140,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},141,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},142,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},143,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},144,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},145,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},146,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},147,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},148,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},149,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},150,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},151,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},152,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},153,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},154,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},155,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},156,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},157,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},158,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},159,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},160,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},161,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},162,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},163,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},164,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},165,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},166,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},167,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},168,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},169,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},170,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},171,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},172,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},173,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},174,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},175,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},176,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},177,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},178,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},179,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},180,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},181,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},182,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},183,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},184,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},185,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},186,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},187,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},188,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},189,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},190,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},191,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},192,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},193,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},194,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},195,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},196,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},197,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},198,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},199,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},200,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},201,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},202,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},203,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},204,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},205,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},206,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},207,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},208,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},209,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},210,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},211,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},212,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},213,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},214,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},215,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},216,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},217,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},218,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},219,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},220,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},221,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},222,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},223,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},224,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},225,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},226,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},227,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},228,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},229,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},230,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},231,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},232,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},233,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},234,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},235,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},236,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},237,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},238,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},239,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},240,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},241,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},242,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},243,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},244,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},245,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},246,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},247,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},248,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},249,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},250,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},251,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},252,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},253,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},254,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},255,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},256,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},257,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},258,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},259,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},260,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},261,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},262,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},263,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},264,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},265,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},266,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},267,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},268,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},269,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},270,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},271,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},272,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},273,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},274,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},275,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},276,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},277,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},278,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},279,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},280,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},281,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},282,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},283,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},284,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},285,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},286,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},287,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},288,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},289,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},290,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},291,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},292,0;auxiliar_moldura_1d44f1d9_d7af_492f_b984_0d7e94f581d2,{7fa8ad61-2f2b-4489-b95c-6dbeafb02ded},293,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},1,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},2,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},3,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},4,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},5,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},6,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},7,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},8,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},9,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},10,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},11,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},12,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},13,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},14,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},15,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},16,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},17,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},18,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},19,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},20,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},21,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},22,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},23,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},24,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},25,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},26,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},27,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},28,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},29,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},30,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},31,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},32,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},33,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},34,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},35,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},36,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},37,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},38,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},39,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},40,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},41,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},42,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},43,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},44,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},45,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},46,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},47,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},48,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},49,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},50,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},51,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},52,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},53,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},54,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},55,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},56,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},57,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},58,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},59,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},60,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},61,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},62,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},63,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},64,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},65,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},66,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},67,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},68,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},69,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},70,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},71,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},72,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},73,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},74,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},75,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},76,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},77,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},78,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},79,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},80,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},81,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},82,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},83,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},84,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},85,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},86,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},87,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},88,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},89,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},90,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},91,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},92,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},93,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},94,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},95,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},96,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},97,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},98,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},99,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},100,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},101,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},102,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},103,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},104,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},105,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},106,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},107,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},108,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},109,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},110,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},111,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},112,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},113,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},114,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},115,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},116,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},117,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},118,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},119,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},120,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},121,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},122,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},123,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},124,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},125,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},126,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},127,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},128,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},129,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},130,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},131,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},132,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},133,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},134,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},135,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},136,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},137,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},138,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},139,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},140,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},141,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},142,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},143,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},144,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},145,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},146,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},147,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},148,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},149,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},150,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},151,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},152,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},153,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},154,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},155,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},156,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},157,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},158,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},159,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},160,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},161,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},162,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},163,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},164,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},165,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},166,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},167,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},168,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},169,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},170,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},171,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},172,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},173,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},174,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},175,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},176,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},177,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},178,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},179,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},180,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},181,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},182,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},183,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},184,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},185,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},186,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},187,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},188,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},189,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},190,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},191,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},192,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},193,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},194,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},195,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},196,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},197,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},198,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},199,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},200,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},201,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},202,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},203,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},204,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},205,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},206,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},207,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},208,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},209,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},210,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},211,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},212,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},213,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},214,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},215,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},216,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},217,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},218,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},219,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},220,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},221,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},222,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},223,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},224,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},225,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},226,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},227,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},228,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},229,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},230,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},231,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},232,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},233,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},234,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},235,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},236,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},237,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},238,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},239,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},240,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},241,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},242,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},243,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},244,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},245,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},246,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},247,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},248,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},249,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},250,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},251,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},252,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},253,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},254,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},255,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},256,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},257,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},258,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},259,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},260,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},261,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},262,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},263,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},264,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},265,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},266,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},267,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},268,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},269,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},270,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},271,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},272,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},273,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},274,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},275,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},276,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},277,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},278,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},279,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},280,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},281,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},282,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},283,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},284,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},285,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},286,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},287,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},288,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},289,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},290,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},291,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},292,0;auxiliar_moldura_bfe5f190_9f76_4192_a33d_d83dd4df18bf,{40771617-6ca2-445e-b41f-303c1cfd4ade},293,0" maskSize="0.20000000000000001" maskEnabled="1" maskOpacity="1" maskType="0" maskJoinStyle="128"/>
            <background shapeSizeUnit="MM" shapeRotation="0" shapeBorderWidthUnit="MM" shapeSizeX="0" shapeOffsetMapUnitScale="3x:0,0,0,0,0,0" shapeSizeMapUnitScale="3x:0,0,0,0,0,0" shapeBorderWidthMapUnitScale="3x:0,0,0,0,0,0" shapeBlendMode="0" shapeType="0" shapeRotationType="0" shapeSVGFile="" shapeSizeY="0" shapeOffsetUnit="MM" shapeDraw="0" shapeRadiiMapUnitScale="3x:0,0,0,0,0,0" shapeFillColor="255,255,255,255" shapeOffsetX="0" shapeOffsetY="0" shapeRadiiY="0" shapeOpacity="1" shapeBorderWidth="0" shapeJoinStyle="64" shapeSizeType="0" shapeRadiiUnit="MM" shapeBorderColor="128,128,128,255" shapeRadiiX="0">
              <symbol force_rhr="0" name="markerSymbol" alpha="1" type="marker" clip_to_extent="1">
                <data_defined_properties>
                  <Option type="Map">
                    <Option value="" name="name" type="QString"/>
                    <Option name="properties"/>
                    <Option value="collection" name="type" type="QString"/>
                  </Option>
                </data_defined_properties>
                <layer enabled="1" locked="0" class="SimpleMarker" pass="0">
                  <Option type="Map">
                    <Option value="0" name="angle" type="QString"/>
                    <Option value="square" name="cap_style" type="QString"/>
                    <Option value="141,90,153,255" name="color" type="QString"/>
                    <Option value="1" name="horizontal_anchor_point" type="QString"/>
                    <Option value="bevel" name="joinstyle" type="QString"/>
                    <Option value="circle" name="name" type="QString"/>
                    <Option value="0,0" name="offset" type="QString"/>
                    <Option value="3x:0,0,0,0,0,0" name="offset_map_unit_scale" type="QString"/>
                    <Option value="MM" name="offset_unit" type="QString"/>
                    <Option value="0,0,0,255" name="outline_color" type="QString"/>
                    <Option value="solid" name="outline_style" type="QString"/>
                    <Option value="0" name="outline_width" type="QString"/>
                    <Option value="3x:0,0,0,0,0,0" name="outline_width_map_unit_scale" type="QString"/>
                    <Option value="MM" name="outline_width_unit" type="QString"/>
                    <Option value="diameter" name="scale_method" type="QString"/>
                    <Option value="2" name="size" type="QString"/>
                    <Option value="3x:0,0,0,0,0,0" name="size_map_unit_scale" type="QString"/>
                    <Option value="MM" name="size_unit" type="QString"/>
                    <Option value="1" name="vertical_anchor_point" type="QString"/>
                  </Option>
                  <prop v="0" k="angle"/>
                  <prop v="square" k="cap_style"/>
                  <prop v="141,90,153,255" k="color"/>
                  <prop v="1" k="horizontal_anchor_point"/>
                  <prop v="bevel" k="joinstyle"/>
                  <prop v="circle" k="name"/>
                  <prop v="0,0" k="offset"/>
                  <prop v="3x:0,0,0,0,0,0" k="offset_map_unit_scale"/>
                  <prop v="MM" k="offset_unit"/>
                  <prop v="0,0,0,255" k="outline_color"/>
                  <prop v="solid" k="outline_style"/>
                  <prop v="0" k="outline_width"/>
                  <prop v="3x:0,0,0,0,0,0" k="outline_width_map_unit_scale"/>
                  <prop v="MM" k="outline_width_unit"/>
                  <prop v="diameter" k="scale_method"/>
                  <prop v="2" k="size"/>
                  <prop v="3x:0,0,0,0,0,0" k="size_map_unit_scale"/>
                  <prop v="MM" k="size_unit"/>
                  <prop v="1" k="vertical_anchor_point"/>
                  <data_defined_properties>
                    <Option type="Map">
                      <Option value="" name="name" type="QString"/>
                      <Option name="properties"/>
                      <Option value="collection" name="type" type="QString"/>
                    </Option>
                  </data_defined_properties>
                </layer>
              </symbol>
              <symbol force_rhr="0" name="fillSymbol" alpha="1" type="fill" clip_to_extent="1">
                <data_defined_properties>
                  <Option type="Map">
                    <Option value="" name="name" type="QString"/>
                    <Option name="properties"/>
                    <Option value="collection" name="type" type="QString"/>
                  </Option>
                </data_defined_properties>
                <layer enabled="1" locked="0" class="SimpleFill" pass="0">
                  <Option type="Map">
                    <Option value="3x:0,0,0,0,0,0" name="border_width_map_unit_scale" type="QString"/>
                    <Option value="255,255,255,255" name="color" type="QString"/>
                    <Option value="bevel" name="joinstyle" type="QString"/>
                    <Option value="0,0" name="offset" type="QString"/>
                    <Option value="3x:0,0,0,0,0,0" name="offset_map_unit_scale" type="QString"/>
                    <Option value="MM" name="offset_unit" type="QString"/>
                    <Option value="128,128,128,255" name="outline_color" type="QString"/>
                    <Option value="no" name="outline_style" type="QString"/>
                    <Option value="0" name="outline_width" type="QString"/>
                    <Option value="MM" name="outline_width_unit" type="QString"/>
                    <Option value="solid" name="style" type="QString"/>
                  </Option>
                  <prop v="3x:0,0,0,0,0,0" k="border_width_map_unit_scale"/>
                  <prop v="255,255,255,255" k="color"/>
                  <prop v="bevel" k="joinstyle"/>
                  <prop v="0,0" k="offset"/>
                  <prop v="3x:0,0,0,0,0,0" k="offset_map_unit_scale"/>
                  <prop v="MM" k="offset_unit"/>
                  <prop v="128,128,128,255" k="outline_color"/>
                  <prop v="no" k="outline_style"/>
                  <prop v="0" k="outline_width"/>
                  <prop v="MM" k="outline_width_unit"/>
                  <prop v="solid" k="style"/>
                  <data_defined_properties>
                    <Option type="Map">
                      <Option value="" name="name" type="QString"/>
                      <Option name="properties"/>
                      <Option value="collection" name="type" type="QString"/>
                    </Option>
                  </data_defined_properties>
                </layer>
              </symbol>
            </background>
            <shadow shadowUnder="0" shadowScale="100" shadowRadiusAlphaOnly="0" shadowColor="0,0,0,255" shadowOffsetMapUnitScale="3x:0,0,0,0,0,0" shadowOpacity="0.69999999999999996" shadowOffsetUnit="MM" shadowBlendMode="6" shadowOffsetDist="1" shadowOffsetGlobal="1" shadowOffsetAngle="135" shadowRadiusMapUnitScale="3x:0,0,0,0,0,0" shadowDraw="0" shadowRadius="1.5" shadowRadiusUnit="MM"/>
            <dd_properties>
              <Option type="Map">
                <Option value="" name="name" type="QString"/>
                <Option name="properties"/>
                <Option value="collection" name="type" type="QString"/>
              </Option>
            </dd_properties>
            <substitutions/>
          </text-style>
          <text-format autoWrapLength="0" multilineAlign="0" formatNumbers="0" reverseDirectionSymbol="0" placeDirectionSymbol="0" wrapChar="" leftDirectionSymbol="&lt;" rightDirectionSymbol=">" plussign="0" decimals="3" useMaxLineLengthForAutoWrap="1" addDirectionSymbol="0"/>
          <placement placement="3" rotationAngle="0" dist="0" quadOffset="4" maxCurvedCharAngleIn="25" xOffset="0" centroidInside="0" overrunDistance="0" offsetUnits="MM" fitInPolygonOnly="0" overrunDistanceUnit="MM" yOffset="0" offsetType="0" rotationUnit="AngleDegrees" labelOffsetMapUnitScale="3x:0,0,0,0,0,0" geometryGeneratorEnabled="1" repeatDistanceMapUnitScale="3x:0,0,0,0,0,0" preserveRotation="1" lineAnchorType="0" distMapUnitScale="3x:0,0,0,0,0,0" repeatDistanceUnits="MM" layerType="LineGeometry" polygonPlacementFlags="2" repeatDistance="200" geometryGenerator="with_variable(&#xd;&#xd;&#xd;&#xa; 'moldura',&#xd;&#xd;&#xd;&#xa; geometry(get_feature('aux_label', 'id', '1')),&#xd;&#xd;&#xd;&#xa;CASE WHEN @moldura is not null &#xd;&#xd;&#xd;&#xa;THEN &#xd;&#xd;&#xd;&#xa;intersection($geometry,  @moldura) &#xd;&#xd;&#xd;&#xa;ELSE&#xd;&#xd;&#xd;&#xa;$geometry&#xd;&#xd;&#xd;&#xa;END&#xd;&#xd;&#xd;&#xa;)" geometryGeneratorType="LineGeometry" placementFlags="10" maxCurvedCharAngleOut="-25" overrunDistanceMapUnitScale="3x:0,0,0,0,0,0" lineAnchorClipping="0" distUnits="MM" priority="5" predefinedPositionOrder="TR,TL,BR,BL,R,L,TSR,BSR" centroidWhole="0" lineAnchorPercent="0.5"/>
          <rendering drawLabels="1" obstacleFactor="1" fontMinPixelSize="3" mergeLines="1" zIndex="0" minFeatureSize="20" maxNumLabels="2000" fontMaxPixelSize="10000" obstacleType="1" scaleVisibility="0" upsidedownLabels="0" labelPerPart="0" fontLimitPixelSize="0" scaleMin="0" scaleMax="0" obstacle="0" limitNumLabels="0" displayAll="0" unplacedVisibility="0"/>
          <dd_properties>
            <Option type="Map">
              <Option value="" name="name" type="QString"/>
              <Option name="properties" type="Map">
                <Option name="BufferColor" type="Map">
                  <Option value="true" name="active" type="bool"/>
                  <Option value="project_color('preto-0_0-0-0_#000000')" name="expression" type="QString"/>
                  <Option value="3" name="type" type="int"/>
                </Option>
                <Option name="Color" type="Map">
                  <Option value="true" name="active" type="bool"/>
                  <Option value="project_color('branco-100_255-255-255_#FFFFFF')" name="expression" type="QString"/>
                  <Option value="3" name="type" type="int"/>
                </Option>
                <Option name="Show" type="Map">
                  <Option value="true" name="active" type="bool"/>
                  <Option value="with_variable(&#xd;&#xa;&#xd;&#xa; 'moldura',&#xd;&#xa;&#xd;&#xa; geometry(get_feature('aux_label', 'id', '1')),&#xd;&#xa;&#xd;&#xa;CASE WHEN @moldura is not null &#xd;&#xa;&#xd;&#xa;THEN &#xd;&#xa;&#xd;&#xa;intersects(  $geometry,  @moldura) &#xd;&#xa;&#xd;&#xa;ELSE&#xd;&#xa;&#xd;&#xa;true&#xd;&#xa;&#xd;&#xa;END&#xd;&#xa;&#xd;&#xa;)" name="expression" type="QString"/>
                  <Option value="3" name="type" type="int"/>
                </Option>
              </Option>
              <Option value="collection" name="type" type="QString"/>
            </Option>
          </dd_properties>
          <callout type="simple">
            <Option type="Map">
              <Option value="pole_of_inaccessibility" name="anchorPoint" type="QString"/>
              <Option value="0" name="blendMode" type="int"/>
              <Option name="ddProperties" type="Map">
                <Option value="" name="name" type="QString"/>
                <Option name="properties"/>
                <Option value="collection" name="type" type="QString"/>
              </Option>
              <Option value="false" name="drawToAllParts" type="bool"/>
              <Option value="0" name="enabled" type="QString"/>
              <Option value="point_on_exterior" name="labelAnchorPoint" type="QString"/>
              <Option value="&lt;symbol force_rhr=&quot;0&quot; name=&quot;symbol&quot; alpha=&quot;1&quot; type=&quot;line&quot; clip_to_extent=&quot;1&quot;>&lt;data_defined_properties>&lt;Option type=&quot;Map&quot;>&lt;Option value=&quot;&quot; name=&quot;name&quot; type=&quot;QString&quot;/>&lt;Option name=&quot;properties&quot;/>&lt;Option value=&quot;collection&quot; name=&quot;type&quot; type=&quot;QString&quot;/>&lt;/Option>&lt;/data_defined_properties>&lt;layer enabled=&quot;1&quot; locked=&quot;0&quot; class=&quot;SimpleLine&quot; pass=&quot;0&quot;>&lt;Option type=&quot;Map&quot;>&lt;Option value=&quot;0&quot; name=&quot;align_dash_pattern&quot; type=&quot;QString&quot;/>&lt;Option value=&quot;square&quot; name=&quot;capstyle&quot; type=&quot;QString&quot;/>&lt;Option value=&quot;5;2&quot; name=&quot;customdash&quot; type=&quot;QString&quot;/>&lt;Option value=&quot;3x:0,0,0,0,0,0&quot; name=&quot;customdash_map_unit_scale&quot; type=&quot;QString&quot;/>&lt;Option value=&quot;MM&quot; name=&quot;customdash_unit&quot; type=&quot;QString&quot;/>&lt;Option value=&quot;0&quot; name=&quot;dash_pattern_offset&quot; type=&quot;QString&quot;/>&lt;Option value=&quot;3x:0,0,0,0,0,0&quot; name=&quot;dash_pattern_offset_map_unit_scale&quot; type=&quot;QString&quot;/>&lt;Option value=&quot;MM&quot; name=&quot;dash_pattern_offset_unit&quot; type=&quot;QString&quot;/>&lt;Option value=&quot;0&quot; name=&quot;draw_inside_polygon&quot; type=&quot;QString&quot;/>&lt;Option value=&quot;bevel&quot; name=&quot;joinstyle&quot; type=&quot;QString&quot;/>&lt;Option value=&quot;60,60,60,255&quot; name=&quot;line_color&quot; type=&quot;QString&quot;/>&lt;Option value=&quot;solid&quot; name=&quot;line_style&quot; type=&quot;QString&quot;/>&lt;Option value=&quot;0.3&quot; name=&quot;line_width&quot; type=&quot;QString&quot;/>&lt;Option value=&quot;MM&quot; name=&quot;line_width_unit&quot; type=&quot;QString&quot;/>&lt;Option value=&quot;0&quot; name=&quot;offset&quot; type=&quot;QString&quot;/>&lt;Option value=&quot;3x:0,0,0,0,0,0&quot; name=&quot;offset_map_unit_scale&quot; type=&quot;QString&quot;/>&lt;Option value=&quot;MM&quot; name=&quot;offset_unit&quot; type=&quot;QString&quot;/>&lt;Option value=&quot;0&quot; name=&quot;ring_filter&quot; type=&quot;QString&quot;/>&lt;Option value=&quot;0&quot; name=&quot;trim_distance_end&quot; type=&quot;QString&quot;/>&lt;Option value=&quot;3x:0,0,0,0,0,0&quot; name=&quot;trim_distance_end_map_unit_scale&quot; type=&quot;QString&quot;/>&lt;Option value=&quot;MM&quot; name=&quot;trim_distance_end_unit&quot; type=&quot;QString&quot;/>&lt;Option value=&quot;0&quot; name=&quot;trim_distance_start&quot; type=&quot;QString&quot;/>&lt;Option value=&quot;3x:0,0,0,0,0,0&quot; name=&quot;trim_distance_start_map_unit_scale&quot; type=&quot;QString&quot;/>&lt;Option value=&quot;MM&quot; name=&quot;trim_distance_start_unit&quot; type=&quot;QString&quot;/>&lt;Option value=&quot;0&quot; name=&quot;tweak_dash_pattern_on_corners&quot; type=&quot;QString&quot;/>&lt;Option value=&quot;0&quot; name=&quot;use_custom_dash&quot; type=&quot;QString&quot;/>&lt;Option value=&quot;3x:0,0,0,0,0,0&quot; name=&quot;width_map_unit_scale&quot; type=&quot;QString&quot;/>&lt;/Option>&lt;prop v=&quot;0&quot; k=&quot;align_dash_pattern&quot;/>&lt;prop v=&quot;square&quot; k=&quot;capstyle&quot;/>&lt;prop v=&quot;5;2&quot; k=&quot;customdash&quot;/>&lt;prop v=&quot;3x:0,0,0,0,0,0&quot; k=&quot;customdash_map_unit_scale&quot;/>&lt;prop v=&quot;MM&quot; k=&quot;customdash_unit&quot;/>&lt;prop v=&quot;0&quot; k=&quot;dash_pattern_offset&quot;/>&lt;prop v=&quot;3x:0,0,0,0,0,0&quot; k=&quot;dash_pattern_offset_map_unit_scale&quot;/>&lt;prop v=&quot;MM&quot; k=&quot;dash_pattern_offset_unit&quot;/>&lt;prop v=&quot;0&quot; k=&quot;draw_inside_polygon&quot;/>&lt;prop v=&quot;bevel&quot; k=&quot;joinstyle&quot;/>&lt;prop v=&quot;60,60,60,255&quot; k=&quot;line_color&quot;/>&lt;prop v=&quot;solid&quot; k=&quot;line_style&quot;/>&lt;prop v=&quot;0.3&quot; k=&quot;line_width&quot;/>&lt;prop v=&quot;MM&quot; k=&quot;line_width_unit&quot;/>&lt;prop v=&quot;0&quot; k=&quot;offset&quot;/>&lt;prop v=&quot;3x:0,0,0,0,0,0&quot; k=&quot;offset_map_unit_scale&quot;/>&lt;prop v=&quot;MM&quot; k=&quot;offset_unit&quot;/>&lt;prop v=&quot;0&quot; k=&quot;ring_filter&quot;/>&lt;prop v=&quot;0&quot; k=&quot;trim_distance_end&quot;/>&lt;prop v=&quot;3x:0,0,0,0,0,0&quot; k=&quot;trim_distance_end_map_unit_scale&quot;/>&lt;prop v=&quot;MM&quot; k=&quot;trim_distance_end_unit&quot;/>&lt;prop v=&quot;0&quot; k=&quot;trim_distance_start&quot;/>&lt;prop v=&quot;3x:0,0,0,0,0,0&quot; k=&quot;trim_distance_start_map_unit_scale&quot;/>&lt;prop v=&quot;MM&quot; k=&quot;trim_distance_start_unit&quot;/>&lt;prop v=&quot;0&quot; k=&quot;tweak_dash_pattern_on_corners&quot;/>&lt;prop v=&quot;0&quot; k=&quot;use_custom_dash&quot;/>&lt;prop v=&quot;3x:0,0,0,0,0,0&quot; k=&quot;width_map_unit_scale&quot;/>&lt;data_defined_properties>&lt;Option type=&quot;Map&quot;>&lt;Option value=&quot;&quot; name=&quot;name&quot; type=&quot;QString&quot;/>&lt;Option name=&quot;properties&quot;/>&lt;Option value=&quot;collection&quot; name=&quot;type&quot; type=&quot;QString&quot;/>&lt;/Option>&lt;/data_defined_properties>&lt;/layer>&lt;/symbol>" name="lineSymbol" type="QString"/>
              <Option value="0" name="minLength" type="double"/>
              <Option value="3x:0,0,0,0,0,0" name="minLengthMapUnitScale" type="QString"/>
              <Option value="MM" name="minLengthUnit" type="QString"/>
              <Option value="0" name="offsetFromAnchor" type="double"/>
              <Option value="3x:0,0,0,0,0,0" name="offsetFromAnchorMapUnitScale" type="QString"/>
              <Option value="MM" name="offsetFromAnchorUnit" type="QString"/>
              <Option value="0" name="offsetFromLabel" type="double"/>
              <Option value="3x:0,0,0,0,0,0" name="offsetFromLabelMapUnitScale" type="QString"/>
              <Option value="MM" name="offsetFromLabelUnit" type="QString"/>
            </Option>
          </callout>
        </settings>
      </rule>
    </rules>
  </labeling>
  <blendMode>0</blendMode>
  <featureBlendMode>0</featureBlendMode>
  <layerGeometryType>1</layerGeometryType>
</qgis>
