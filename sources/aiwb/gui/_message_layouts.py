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


''' Per-message conversation layouts with Panel widgets. '''


from panel.layout import Column, HSpacer, Row
from panel.pane import JSON, Markdown
from panel.widgets import Button, StaticText, Toggle

from .classes import AdaptiveTextArea, ConversationMessage

from ._layout_shared import (
    _action_button_attributes,
    _css_code_overflow,
    _icon_button_attributes,
    _message_column_width_attributes,
    _message_header_attributes,
    sizes,
)


conversation_message_common_layout = {
    'row_canister': dict(
        component_class = Row,
        component_arguments = dict(
            height_policy = 'auto', width_policy = 'max',
        ),
        contains = [
            'spacer_left',
            'row_header',
            'rehtml_message',
            'spacer_right',
        ],
    ),
    'spacer_left': dict( component_class = HSpacer ),
    'row_header': dict(
        component_class = Row,
        component_arguments = dict( **_message_header_attributes ),
        contains = [ 'toggle_active', ],
    ),
    'toggle_active': dict(
        component_class = Toggle,
        component_arguments = dict(
            value = False, **_icon_button_attributes,
        ),
        event_functions = dict( value = 'on_toggle_message_active' ),
    ),
    'rehtml_message': dict(
        component_class = ConversationMessage,
        contains = [ 'row_content' ],
        component_arguments = dict(
            height_policy = 'auto', width_policy = 'max',
            margin = 0,
            **_message_column_width_attributes,
        ),
    ),
    'row_content': dict(
        component_class = Row,
        component_arguments = dict(
            height_policy = 'auto', width_policy = 'max',
        ),
        # TODO: Replace 'text_message' with 'pane_content'.
        contains = [ 'text_message', 'column_edit', 'row_actions' ],
    ),
    'column_edit': dict(
        component_class = Column,
        component_arguments = dict(
            height_policy = 'auto', width_policy = 'max',
            visible = False,
        ),
        contains = [
            'text_message_edit',
            'row_edit_actions',
        ],
    ),
    'text_message_edit': dict(
        component_class = AdaptiveTextArea,
        component_arguments = dict(
            height_policy = 'auto', width_policy = 'max',
            max_height = 240,
            margin = sizes.standard_margin,
            submission_behavior = 'slack-alt',
            **_message_column_width_attributes,
        ),
        event_functions = dict(
            content_update_event = 'on_change_message_edit',
            submission_event = 'on_submit_message_edit',
        ),
    ),
    'row_edit_actions': dict(
        component_class = Row,
        contains = [
            'button_edit_submit',
            'button_edit_cancel',
        ],
    ),
    'button_edit_submit': dict(
        component_class = Button,
        component_arguments = dict(
            name = 'Submit',
            button_type = 'primary',
            **_action_button_attributes,
        ),
        event_functions = dict( on_click = 'on_click_message_edit_submit' ),
    ),
    'button_edit_cancel': dict(
        component_class = Button,
        component_arguments = dict(
            name = 'Cancel',
            button_type = 'default',
            **_action_button_attributes,
        ),
        event_functions = dict( on_click = 'on_click_message_edit_cancel' ),
    ),
    'row_actions': dict(
        component_class = Row,
        component_arguments = dict(
            styles = {
                # TODO: Use theme colors.
                'background-color': '#e8e8e8',
                'border-radius': '5%',
                'box-shadow': '-2px 2px 3px rgba(0, 0, 0, 0.2)',
                'padding': f"{sizes.element_margin}px",
                'position': 'absolute',
                'right': f"{sizes.standard_margin}px",
                'top': f"{sizes.standard_margin}px",
                'z-order': '5',
            },
            visible = False,
        ),
        contains = [
            'toggle_pinned',
            # TODO: Vertical separator.
            'toggle_details',
            'button_copy',
            'button_delete',
            'button_edit',
            'button_fork',
            'button_invoke',
            'button_regenerate',
        ],
    ),
    'toggle_pinned': dict(
        component_class = Toggle,
        component_arguments = dict(
            #name = '📌',
            icon = 'pin', # TODO: Alternate with 'pinned'.
            value = False,
            **_icon_button_attributes,
        ),
        event_functions = dict( value = 'on_toggle_message_pinned' ),
    ),
    'toggle_details': dict(
        component_class = Toggle,
        component_arguments = dict(
            icon = 'eye',
            value = False,
            visible = False,
            **_icon_button_attributes,
        ),
        event_functions = dict( value = 'on_toggle_invocation_details' ),
    ),
    'button_copy': dict(
        component_class = Button,
        component_arguments = dict(
            icon = 'copy',
            **_icon_button_attributes,
        ),
        event_functions = dict( on_click = 'on_click_copy_message' ),
    ),
    'button_delete': dict(
        component_class = Button,
        component_arguments = dict(
            icon = 'trash',
            visible = False,
            **_icon_button_attributes,
        ),
    ),
    'button_edit': dict(
        component_class = Button,
        component_arguments = dict(
            icon = 'edit',
            visible = False,
            **_icon_button_attributes,
        ),
        event_functions = dict( on_click = 'on_click_message_edit' ),
    ),
    'button_fork': dict(
        component_class = Button,
        component_arguments = dict(
            icon = 'git-fork',
            visible = False,
            **_icon_button_attributes,
        ),
        event_functions = dict( on_click = 'on_click_fork_conversation' ),
    ),
    'button_invoke': dict(
        component_class = Button,
        component_arguments = dict(
            icon = 'function',
            visible = False,
            **_icon_button_attributes,
        ),
        event_functions = dict( on_click = 'on_click_use_invocables' ),
    ),
    'button_regenerate': dict(
        component_class = Button,
        component_arguments = dict(
            icon = 'reload',
            visible = False,
            **_icon_button_attributes,
        ),
    ),
    'spacer_right': dict( component_class = HSpacer ),
}

json_conversation_message_layout = conversation_message_common_layout.copy( )
json_conversation_message_layout.update( {
    'text_message': dict(
        component_class = JSON,
        component_arguments = dict(
            depth = 0, theme = 'light',
            height_policy = 'auto', width_policy = 'max',
            margin = sizes.standard_margin,
            styles = { 'overflow': 'auto' },
            **_message_column_width_attributes,
        ),
    ),
} )

plain_conversation_message_layout = conversation_message_common_layout.copy( )
plain_conversation_message_layout.update( {
    'text_message': dict(
        component_class = StaticText,
        component_arguments = dict(
            height_policy = 'auto', width_policy = 'max',
            margin = sizes.standard_margin,
            styles = { 'overflow': 'auto' },
            **_message_column_width_attributes,
        ),
    ),
} )

rich_conversation_message_layout = conversation_message_common_layout.copy( )
rich_conversation_message_layout.update( {
    'text_message': dict(
        component_class = Markdown,
        component_arguments = dict(
            height_policy = 'auto', width_policy = 'max',
            margin = sizes.standard_margin,
            styles = { 'overflow': 'auto' },
            stylesheets = [ _css_code_overflow ],
            **_message_column_width_attributes,
        ),
    ),
} )

# Per OpenSpec define-invocation-data-contract (GUI Display Projection
# Boundary, scenarios "Default user display shows normalized fields only"
# and "Debug affordance exposes raw envelope on demand"): invocation
# canisters default to a markdown render of the normalized projection
# `(name, arguments, correlation_id, processor)`. The per-message
# `toggle_details` affordance on the `row_actions` bar surfaces the raw
# provider envelope on explicit opt-in; default state is off.
invocation_message_layout = conversation_message_common_layout.copy( )
invocation_message_layout.update( {
    'text_message': dict(
        component_class = Markdown,
        component_arguments = dict(
            height_policy = 'auto', width_policy = 'max',
            margin = sizes.standard_margin,
            styles = { 'overflow': 'auto' },
            stylesheets = [ _css_code_overflow ],
            **_message_column_width_attributes,
        ),
    ),
} )
