# vim: set filetype=python fileencoding=utf-8:
# -*- coding: utf-8 -*-

#============================================================================#
#                                                                            #
#  Licensed under the Apache License, Version 2.0 (the "License");           #
#  you may not use this file except in compliance with the License.          #
#  You may obtain a copy of the License at                                   #
#                                                                            #
#      http://www.apache.org/licenses/LICENSE-2.0                            #
#                                                                            #
#  Unless required by applicable law or agreed to in writing, software       #
#  distributed under the License is distributed on an "AS IS" BASIS,         #
#  WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.  #
#  See the License for the specific language governing permissions and       #
#  limitations under the License.                                            #
#                                                                            #
#============================================================================#


from types import SimpleNamespace # TODO: Immutable.


sizes = SimpleNamespace(
    action_button_height = 40,
    action_button_width = 120,
    element_margin = 2,
    icon_button_height = 40, # distortion if smaller, Bokeh/Panel limitation
    icon_size = '1em',
    message_width_max = 640,
    message_width_min = 480,
    sidebar_width_max = 336,
    standard_margin = 5,
)
sizes.icon_button_width = sizes.icon_button_height
sizes.actions_height = sizes.icon_button_height + 2 * sizes.element_margin
sizes.actions_width = (
      1 * sizes.icon_button_width
    + 2 * sizes.element_margin
    + 10 # border widths + extra fudge
)
sizes.prompt_width = sizes.message_width_max # - 2 * sizes.standard_margin


_css_code_overflow = '''
div[class="codehilite"] {
    overflow-x: auto;
}
'''


_action_button_attributes = dict(
    button_style = 'solid', # button_type = 'light',
    height = sizes.action_button_height, height_policy = 'fixed',
    width = sizes.action_button_width, width_policy = 'fixed',
)

_icon_button_attributes = dict(
    align = 'center',
    button_style = 'outline', button_type = 'light',
    height = sizes.icon_button_height, width = sizes.icon_button_width,
    height_policy = 'fixed', width_policy = 'fixed',
    margin = sizes.element_margin,
)

_message_column_width_attributes = dict(
    max_width = sizes.message_width_max, min_width = sizes.message_width_min,
    width = sizes.message_width_max,
)

_message_header_attributes = dict(
    height_policy = 'auto', width_policy = 'max',
    margin = sizes.standard_margin,
    max_width = sizes.actions_width, width = sizes.actions_width,
)
