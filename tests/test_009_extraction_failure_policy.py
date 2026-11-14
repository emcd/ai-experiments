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
#  distributed under the License is distributed on an "AS IS" BASIS,        #
#  WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.  #
#  See the License for the specific language governing permissions and        #
#  limitations under the License.                                            #
#                                                                            #
#============================================================================#


''' Extraction failure policy coverage for the GUI auto and manual paths.

    Per OpenSpec artifacts/invocables/7 (BE Invocables design input):

    - Both the auto-execute and the manual Invoke path fail visibly.
      The ``silent_extraction_failure`` flag is structural-only; it maps
      to the converser's ``ignore_invalid_canister`` and softens only
      canister-level faults. Per-descriptor faults, Provider-processor
      refusals, and count mismatches raise regardless.
    - Provider-processor descriptors never execute locally and are never
      silenced.
    - "No tools to run" is the only recoverable case: the auto loop ends
      without an error toast.

    The extraction cases run through the real OpenAI converser and the
    real descriptor-to-request binding. The entrypoint cases run the real
    chat loop and the real Invoke handler; only the model registry, the
    controls, the persistence writes, and the Panel row construction are
    mocked. '''


from __future__ import annotations

import asyncio
import types as _types
import unittest.mock as _mock
from uuid import uuid4

from sources.aiwb.gui import actions as _actions
from sources.aiwb.gui import events as _events
from sources.aiwb.messages.core import Role
from sources.aiwb.providers import exceptions as _prov_exc
from sources.aiwb.providers.clients.openai.conversers import (
    Conversers as _OpenAiConversers,
)


class _Canister:
    ''' Empty message canister, as an invocation canister carries no
        contents. '''

    def __init__( self, role, attributes ):
        self.role = role
        self.attributes = attributes

    def __len__( self ):
        return 0

    def __getitem__( self, index ):
        raise IndexError( index )


class _History( list ):
    ''' Conversation history list exposing the ``objects`` alias. '''

    @property
    def objects( self ):
        return list( self )

    @objects.setter
    def objects( self, value ):
        self[ : ] = list( value )


class _RecordingInvocable:
    ''' Invocable which records every invocation it receives. '''

    def __init__( self ):
        self.calls = [ ]

    async def __call__( self, context, arguments ):
        self.calls.append( ( context.correlation_id, arguments ) )
        return { 'ok': True }


class _SpyConversers:
    ''' Wraps the real OpenAI converser, recording forwarded arguments.

        The delegate performs the real extraction, so the recorded
        arguments are the ones the real converser received. '''

    def __init__( self ):
        self.delegate = _OpenAiConversers( )
        self.calls = [ ]

    def requests_from_canister( self, model, auxdata, **kwargs ):
        self.calls.append( dict( kwargs ) )
        return self.delegate.requests_from_canister(
            model, auxdata, **kwargs )

    async def execute_invocation( self, model, request ):
        return await self.delegate.execute_invocation( model, request )


_READ_ARGS = '{"location":"mock://a"}'


def _build_application_invoker( name, invocable ):
    ''' Builds an Application-processor invoker around a recording. '''
    from sources.aiwb.invocables.core import Invoker
    from sources.aiwb.invocables.ensembles.io.deduplicators import (
        IoContentDeduplicator,
    )
    schema = {
        'type': 'object',
        'properties': { 'location': { 'type': 'string' } },
        'required': [ 'location' ],
    }

    class _Ensemble:
        name = 'smoke'

    return Invoker(
        name = name,
        ensemble = _Ensemble( ),  # type: ignore[arg-type]
        invocable = invocable,
        argschema = dict( schema ),
        deduplicator_class = IoContentDeduplicator,
        processor = 'application',
    )


def _tool_call( call_id, name, arguments_json ):
    return {
        'type': 'function',
        'id': call_id,
        'function': { 'name': name, 'arguments': arguments_json },
    }


def _build_canister(
    descriptors = None, tool_calls = None, *, provider = 'openai',
    role = Role.Invocation,
):
    ''' Builds a message canister carrying normalized descriptors. '''
    attributes = _types.SimpleNamespace(
        behaviors = [ 'active' ],
        model_context = {
            'provider': provider,
            'model': 'gpt-test',
            'supplement': (
                { } if tool_calls is None
                else { 'tool_calls': tool_calls } ),
        },
    )
    if descriptors is not None:
        attributes.invocation_data = descriptors
    return _Canister( role = role, attributes = attributes )


def _build_model( conversers, provider = 'openai' ):
    return _types.SimpleNamespace(
        provider = _types.SimpleNamespace( name = provider ),
        name = 'gpt-test',
        attributes = _types.SimpleNamespace( supports_invocations = True ),
        client = _types.SimpleNamespace( conversers = conversers ),
    )


def _build_message_components( canister, index = 0 ):
    ''' Builds the per-message GUI components a real canister needs. '''
    return _types.SimpleNamespace(
        canister__ = canister,
        index__ = index,
        text_message = _types.SimpleNamespace( object = None ),
        toggle_active = _types.SimpleNamespace( value = True ),
        toggle_pinned = _types.SimpleNamespace( value = False ),
    )


def _build_components( message_components, invokers, conversers ):
    ''' Builds a components mock exposing what the chat loop reads. '''
    descriptor = _types.SimpleNamespace(
        identity = 'conversation-0', timestamp = 0,
        title = '', labels = ( ),
    )
    components = _types.SimpleNamespace(
        column_conversation_history = _History( [
            _types.SimpleNamespace( gui__ = message_components ),
        ] ),
        column_conversations_indicators = _types.SimpleNamespace(
            current_descriptor__ = descriptor,
            descriptors__ = { descriptor.identity: descriptor },
        ),
        auxdata__ = _types.SimpleNamespace(
            invocables = _types.SimpleNamespace( invokers = invokers ),
        ),
        checkbox_auto_functions = _types.SimpleNamespace( value = True ),
        checkbox_deduplicate_invocations = _types.SimpleNamespace(
            value = False ),
        selector_user_prompt_class = _types.SimpleNamespace(
            value = 'freeform' ),
        text_canned_prompt = _types.SimpleNamespace( object = '' ),
        text_freeform_prompt = _types.SimpleNamespace(
            value = '', clear = lambda: None ),
        text_conversation_status = _types.SimpleNamespace(
            value = '', visible = False ),
        spinner_ai_progress = _types.SimpleNamespace(
            value = False, visible = False ),
        text_autoscroll_status = _types.SimpleNamespace( value = '' ),
        toggle_summarize = _types.SimpleNamespace( value = False ),
        mutex__ = _types.SimpleNamespace( locked = lambda: False ),
    )
    message_components.parent__ = components
    return components


def _run( coroutine ):
    loop = asyncio.new_event_loop( )
    try: return loop.run_until_complete( coroutine )
    finally: loop.close( )


def _patch_model_boundaries( model ):
    ''' Patches the model-registry and controls boundaries.

        The converser, the descriptor binding, and the extraction
        helpers all remain the real implementations. '''
    from sources.aiwb.gui import invocables as _gui_invocables
    return (
        _mock.patch.object(
            _gui_invocables._providers, 'package_controls',
            return_value = { } ),
        _mock.patch.object(
            _gui_invocables._providers, 'access_model_selection',
            new = _mock.AsyncMock( return_value = model ) ),
    )


def _patch_persistence_boundaries( ):
    ''' Patches the persistence writes and the Panel row construction. '''
    from sources.aiwb.gui import updaters as _updaters
    return (
        _mock.patch.object(
            _updaters, 'update_and_save_conversation', _mock.AsyncMock( ) ),
        _mock.patch.object(
            _updaters, 'update_and_save_conversations_index',
            _mock.AsyncMock( ) ),
        _mock.patch.object(
            _updaters, 'add_message', _mock.Mock( ) ),
    )


def _patch_action_model_access( model ):
    ''' Patches the model access the action module performs directly. '''
    return _mock.patch.object(
        _actions, '_providers',
        _types.SimpleNamespace(
            access_model_selection = _mock.AsyncMock( return_value = model ),
            package_controls = _mock.Mock( return_value = { } ),
        ) )


def _chat_turns( message_components, final_components ):
    ''' Builds a chat mock which serves the tool turn, then the answer. '''
    return _mock.AsyncMock(
        side_effect = [ message_components, final_components ] )


# -- Real extraction through the real converser --------------------------

def test_001_structural_fault_quiet_when_silent( ):
    ''' A foreign-provider canister is a structural fault. With
        silent_extraction_failure=True the real converser returns an
        empty request sequence instead of raising. '''
    from sources.aiwb.gui import invocables as _gui_invocables
    conversers = _SpyConversers( )
    model = _build_model( conversers )
    canister = _build_canister(
        descriptors = [ {
            'name': 'read', 'arguments': { 'location': 'mock://a' },
            'correlation_id': uuid4( ).hex, 'processor': 'application',
        } ],
        tool_calls = [ _tool_call( 'call_1', 'read', _READ_ARGS ) ],
        provider = 'anthropic',
    )
    components = _build_components(
        _build_message_components( canister ), { }, conversers )
    boundaries = _patch_model_boundaries( model )
    with boundaries[0], boundaries[1]:
        requests = _run( _gui_invocables.extract_invocation_requests(
            components, silent_extraction_failure = True ) )
    assert len( requests ) == 0


def test_002_structural_fault_raises_when_not_silent( ):
    ''' The same foreign-provider canister raises when the flag is
        off, so the failure is visible to the operator. '''
    from sources.aiwb.gui import invocables as _gui_invocables
    conversers = _SpyConversers( )
    model = _build_model( conversers )
    canister = _build_canister(
        descriptors = [ {
            'name': 'read', 'arguments': { 'location': 'mock://a' },
            'correlation_id': uuid4( ).hex, 'processor': 'application',
        } ],
        tool_calls = [ _tool_call( 'call_1', 'read', _READ_ARGS ) ],
        provider = 'anthropic',
    )
    components = _build_components(
        _build_message_components( canister ), { }, conversers )
    boundaries = _patch_model_boundaries( model )
    with boundaries[0], boundaries[1]:
        try:
            _run( _gui_invocables.extract_invocation_requests(
                components, silent_extraction_failure = False ) )
        except _prov_exc.ProviderIncompatibilityError:
            pass
        else:
            raise AssertionError( 'Expected ProviderIncompatibilityError.' )


def test_003_missing_invocation_data_is_structural( ):
    ''' A canister with no invocation_data at all is a structural fault:
        quiet when silent, an error when not. '''
    from sources.aiwb.gui import invocables as _gui_invocables
    conversers = _SpyConversers( )
    model = _build_model( conversers )
    canister = _build_canister( descriptors = None, tool_calls = None )
    components = _build_components(
        _build_message_components( canister ), { }, conversers )
    boundaries = _patch_model_boundaries( model )
    with boundaries[0], boundaries[1]:
        requests = _run( _gui_invocables.extract_invocation_requests(
            components, silent_extraction_failure = True ) )
        assert len( requests ) == 0
        try:
            _run( _gui_invocables.extract_invocation_requests(
                components, silent_extraction_failure = False ) )
        except _prov_exc.InvocationFieldAbsence:
            pass
        else:
            raise AssertionError( 'Expected InvocationFieldAbsence.' )


def test_004_provider_refusal_raises_even_when_silent( ):
    ''' A Provider-processor descriptor is refused at descriptor bind,
        which happens after the structural-soft path. The flag therefore
        cannot silence it, and the local invoker is never called. '''
    from sources.aiwb.gui import invocables as _gui_invocables
    invocable = _RecordingInvocable( )
    invoker = _build_application_invoker( 'read', invocable )
    conversers = _SpyConversers( )
    model = _build_model( conversers )
    canister = _build_canister(
        descriptors = [ {
            'name': 'read', 'arguments': { 'location': 'mock://a' },
            'correlation_id': uuid4( ).hex, 'processor': 'provider',
        } ],
        tool_calls = [ _tool_call( 'call_1', 'read', _READ_ARGS ) ],
    )
    invokers = { 'read': invoker }
    components = _build_components(
        _build_message_components( canister ), invokers, conversers )
    boundaries = _patch_model_boundaries( model )
    with boundaries[0], boundaries[1]:
        try:
            _run( _gui_invocables.extract_invocation_requests(
                components, silent_extraction_failure = True ) )
        except _prov_exc.ProviderInvocationLocalExecution as exc:
            assert 'read' in str( exc )
        else:
            raise AssertionError(
                'Expected ProviderInvocationLocalExecution.' )
    assert invocable.calls == [ ]


# -- Entry points --------------------------------------------------------

def test_005_auto_path_forwards_fail_visible_flag( ):
    ''' The auto-execute path forwards the fail-visible flag to the
        converser and runs the batch when the descriptors are valid. '''
    invocable = _RecordingInvocable( )
    invoker = _build_application_invoker( 'read', invocable )
    conversers = _SpyConversers( )
    model = _build_model( conversers )
    canister = _build_canister(
        descriptors = [ {
            'name': 'read', 'arguments': { 'location': 'mock://a' },
            'correlation_id': uuid4( ).hex, 'processor': 'application',
        } ],
        tool_calls = [ _tool_call( 'call_1', 'read', _READ_ARGS ) ],
    )
    message_components = _build_message_components( canister )
    final_components = _build_message_components(
        _build_canister( descriptors = None, role = Role.Assistant ) )
    invokers = { 'read': invoker }
    components = _build_components(
        message_components, invokers, conversers )
    boundaries = _patch_model_boundaries( model )
    persistence = _patch_persistence_boundaries( )
    with boundaries[0], boundaries[1], \
         persistence[0], persistence[1], persistence[2], \
         _mock.patch.object(
            _actions, '_chat',
            _chat_turns( message_components, final_components ) ), \
         _patch_action_model_access( model ):
        _run( _actions.chat( components ) )
    assert len( conversers.calls ) == 1
    assert conversers.calls[ 0 ][ 'ignore_invalid_canister' ] is False
    assert len( invocable.calls ) == 1


def test_006_manual_path_forwards_fail_visible_flag( ):
    ''' The manual Invoke path forwards the same fail-visible flag. '''
    invocable = _RecordingInvocable( )
    invoker = _build_application_invoker( 'read', invocable )
    conversers = _SpyConversers( )
    model = _build_model( conversers )
    canister = _build_canister(
        descriptors = [ {
            'name': 'read', 'arguments': { 'location': 'mock://a' },
            'correlation_id': uuid4( ).hex, 'processor': 'application',
        } ],
        tool_calls = [ _tool_call( 'call_1', 'read', _READ_ARGS ) ],
    )
    message_components = _build_message_components( canister )
    invokers = { 'read': invoker }
    _build_components( message_components, invokers, conversers )
    boundaries = _patch_model_boundaries( model )
    persistence = _patch_persistence_boundaries( )
    with boundaries[0], boundaries[1], \
         persistence[0], persistence[1], persistence[2], \
         _patch_action_model_access( model ):
        _run( _events.on_click_use_invocables(
            message_components, _types.SimpleNamespace( ) ) )
    assert len( conversers.calls ) == 1
    assert conversers.calls[ 0 ][ 'ignore_invalid_canister' ] is False
    assert len( invocable.calls ) == 1


def test_007_mixed_batch_makes_no_local_calls( ):
    ''' A batch with one valid and one inaccessible descriptor is
        batch-fatal: no local invocation happens, and the failure is
        reported through the conversation status. '''
    invocable = _RecordingInvocable( )
    invoker = _build_application_invoker( 'read', invocable )
    conversers = _SpyConversers( )
    model = _build_model( conversers )
    canister = _build_canister(
        descriptors = [ {
            'name': 'read', 'arguments': { 'location': 'mock://a' },
            'correlation_id': uuid4( ).hex, 'processor': 'application',
        }, {
            'name': 'no_such_tool', 'arguments': { 'x': 1 },
            'correlation_id': uuid4( ).hex, 'processor': 'application',
        } ],
        tool_calls = [
            _tool_call( 'call_1', 'read', _READ_ARGS ),
            _tool_call( 'call_2', 'no_such_tool', '{"x":1}' ),
        ],
    )
    message_components = _build_message_components( canister )
    final_components = _build_message_components(
        _build_canister( descriptors = None, role = Role.Assistant ) )
    invokers = { 'read': invoker }
    components = _build_components(
        message_components, invokers, conversers )
    boundaries = _patch_model_boundaries( model )
    persistence = _patch_persistence_boundaries( )
    with boundaries[0], boundaries[1], \
         persistence[0], persistence[1], persistence[2], \
         _mock.patch.object(
            _actions, '_chat',
            _chat_turns( message_components, final_components ) ), \
         _patch_action_model_access( model ):
        try:
            _run( _actions.chat( components ) )
        except _prov_exc.InvocableInaccessibility:
            pass
        else:
            raise AssertionError( 'Expected InvocableInaccessibility.' )
    assert invocable.calls == [ ]
    assert components.text_conversation_status.visible is True
    assert 'no_such_tool' in components.text_conversation_status.value


def test_008_no_tools_terminates_loop_quietly( ):
    ''' An assistant turn without invocation_data ends the auto loop
        before any extraction, and raises no error status. '''
    conversers = _SpyConversers( )
    model = _build_model( conversers )
    canister = _build_canister(
        descriptors = None, tool_calls = None, role = Role.Assistant )
    message_components = _build_message_components( canister )
    components = _build_components(
        message_components, { }, conversers )
    boundaries = _patch_model_boundaries( model )
    persistence = _patch_persistence_boundaries( )
    with boundaries[0], boundaries[1], \
         persistence[0], persistence[1], persistence[2], \
         _mock.patch.object(
            _actions, '_chat',
            _mock.AsyncMock( return_value = message_components ) ), \
         _patch_action_model_access( model ):
        _run( _actions.chat( components ) )
    assert conversers.calls == [ ]
    assert components.text_conversation_status.visible is False


def test_009_manual_provider_refusal_reports_error( ):
    ''' The manual Invoke path surfaces a Provider refusal through the
        conversation status, matching the auto path. '''
    invocable = _RecordingInvocable( )
    invoker = _build_application_invoker( 'read', invocable )
    conversers = _SpyConversers( )
    model = _build_model( conversers )
    canister = _build_canister(
        descriptors = [ {
            'name': 'read', 'arguments': { 'location': 'mock://a' },
            'correlation_id': uuid4( ).hex, 'processor': 'provider',
        } ],
        tool_calls = [ _tool_call( 'call_1', 'read', _READ_ARGS ) ],
    )
    message_components = _build_message_components( canister )
    invokers = { 'read': invoker }
    components = _build_components(
        message_components, invokers, conversers )
    boundaries = _patch_model_boundaries( model )
    persistence = _patch_persistence_boundaries( )
    with boundaries[0], boundaries[1], \
         persistence[0], persistence[1], persistence[2], \
         _patch_action_model_access( model ):
        try:
            _run( _events.on_click_use_invocables(
                message_components, _types.SimpleNamespace( ) ) )
        except _prov_exc.ProviderInvocationLocalExecution:
            pass
        else:
            raise AssertionError(
                'Expected ProviderInvocationLocalExecution.' )
    assert invocable.calls == [ ]
    assert components.text_conversation_status.visible is True
    assert 'read' in components.text_conversation_status.value
