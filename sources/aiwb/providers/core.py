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


''' Core classes and functions for AI providers. '''


from . import __


ClientImplement = __.typx.TypeVar( 'ClientImplement', covariant = True )
ProviderVariants = __.typx.TypeVar( 'ProviderVariants', covariant = True )

InvocationDescriptor: __.typx.TypeAlias = (
    __.cabc.Mapping[ str, __.typx.Any ] )

_CORRELATION_ID_UUID_VERSION = 4


class ResponseIndices( __.immut.DataclassObject ):
    ''' Tracks canisters and callback references by response index. '''

    canisters: __.accret.Dictionary[ int, __.MessageCanister ]
    records: __.accret.Dictionary[ int, dict[ str, __.typx.Any ] ]
    references: __.accret.Dictionary[ int, __.typx.Any ]


class ClientDefaults( __.immut.DataclassObject ):
    ''' Collection of default values for AI provider. '''

    converser_model: __.cabc.Sequence[ str ] = ( )

    @classmethod
    def from_descriptor(
        selfclass,
        descriptor: __.cabc.Mapping[ str, __.typx.Any ],
    ) -> __.typx.Self:
        ''' Produces client defaults instance from descriptor. '''
        args = __.accret.Dictionary( )
        for arg_name in ( 'converser-model', ):
            arg = descriptor.get( arg_name )
            if None is arg: continue
            if isinstance( arg, str ): arg = ( arg, )
            arg_name_ = arg_name.replace( '-', '_' )
            args[ arg_name_ ] = arg
        return selfclass( **args )


class ClientAttributes( __.immut.DataclassObject ):
    ''' Common attributes for AI provider clients. '''

    defaults: ClientDefaults = __.dcls.field(
        default_factory = ClientDefaults )

    @classmethod
    def from_descriptor(
        selfclass,
        descriptor: __.cabc.Mapping[ str, __.typx.Any ],
    ) -> __.typx.Self:
        ''' Produces client attributes instance from descriptor. '''
        return selfclass(
            **selfclass.init_args_from_descriptor( descriptor ) )

    @classmethod
    def init_args_from_descriptor(
        selfclass,
        descriptor: __.cabc.Mapping[ str, __.typx.Any ],
    ) -> __.cabc.Mapping[ str, __.typx.Any ]:
        ''' Extracts dictionary of initializer arguments from descriptor. '''
        args = __.accret.Dictionary( )
        args[ 'defaults' ] = (
            ClientDefaults.from_descriptor(
                descriptor.get( 'defaults', { } ) ) )
        return args


class ConversationReactors( __.immut.DataclassObject ):
    ''' Callbacks for AI provider to correspond with caller. '''

    allocator: __.typx.Callable[ [ __.MessageCanister ], __.typx.Any ] = (
        lambda canister: canister )
    deallocator: __.typx.Callable[ [ __.typx.Any ], None ] = (
        lambda handle: None )
    failure_notifier: __.typx.Callable[ [ str ], None ] = (
        lambda status: None )
    progress_notifier: __.typx.Callable[ [ int ], None ] = (
        lambda tokens_count: None )
    success_notifier: __.typx.Callable[ [ __.typx.Any ], None ] = (
        lambda status: None )
    updater: __.typx.Callable[ [ __.typx.Any ], None ] = (
        lambda handle: None )


class ModelAddress( __.immut.DataclassObject ):
    ''' Stable identity of a model within a provider client. '''

    provider: str
    client: str
    genus: 'ModelGenera'
    name: str


class ModelDescriptor( __.immut.DataclassObject ):
    ''' Runtime descriptor for operating on a provider model. '''

    address: ModelAddress
    client: __.typx.Any # TODO: Narrow after interface module split.
    attributes: __.typx.Any # TODO: Narrow after interface module split.


class DataFormatPreferences( __.enum.Enum ): # TODO: Python 3.11: StrEnum
    ''' Preferred data formats for AI model input or output. '''

    Indefinite =    '#indefinite#'
    JSON =          'JSON'
    XML =           'XML'


class MathFormatPreferences( __.enum.Enum ): # TODO: Python 3.11: StrEnum
    ''' Preferred math expression formats for AI model input or output. '''

    Indefinite =    '#indefinite#'
    MathJax =       'MathJax' # $$ .. $$, \[ .. \], \( .. \)


class TextFormatPreferences( __.enum.Enum ): # TODO: Python 3.11: StrEnum
    ''' Preferred text prose formats for AI model input or output. '''

    Indefinite =    '#indefinite#'
    Markdown =      'Markdown'


class ConverserModalities( __.enum.Enum ): # TODO: Python 3.11: StrEnum
    ''' Supportable input modalities for AI chat models. '''

    Audio       = 'audio'
    Pictures    = 'pictures'
    Text        = 'text'


class ConverserFormatPreferences(
    __.immut.DataclassObject
):
    ''' Preferred formats for converser model requests and responses. '''

    request_data: DataFormatPreferences = DataFormatPreferences.Indefinite
    request_math: MathFormatPreferences = MathFormatPreferences.Indefinite
    request_text: TextFormatPreferences = TextFormatPreferences.Indefinite
    response_data: DataFormatPreferences = DataFormatPreferences.Indefinite
    response_math: MathFormatPreferences = MathFormatPreferences.Indefinite
    response_text: TextFormatPreferences = TextFormatPreferences.Indefinite

    @classmethod
    def from_descriptor(
        selfclass,
        descriptor: __.cabc.Mapping[ str, __.typx.Any ],
    ) -> __.typx.Self:
        args = __.accret.Dictionary( )
        for arg_species in ( 'data', 'math', 'text' ):
            match arg_species:
                case 'data': preferences_class = DataFormatPreferences
                case 'math': preferences_class = MathFormatPreferences
                case 'text': preferences_class = TextFormatPreferences
            for arg_genus in ( 'request', 'response' ):
                arg_name = f"{arg_genus}-{arg_species}"
                arg = descriptor.get( arg_name )
                if None is arg: continue
                arg_name_ = arg_name.replace( '-', '_' )
                args[ arg_name_ ] = preferences_class( arg )
        return selfclass( **args )


class ConverserTokensLimits(
    __.immut.DataclassObject
):
    ''' Various limits on number of tokens in chat completion. '''

    # TODO? per_prompt
    per_response: int = 0
    total: int = 0

    @classmethod
    def from_descriptor(
        selfclass,
        descriptor: __.cabc.Mapping[ str, __.typx.Any ],
    ) -> __.typx.Self:
        args = __.accret.Dictionary( )
        for arg_name in ( 'per-response', 'total' ):
            arg = descriptor.get( arg_name )
            if None is arg: continue
            arg_name_ = arg_name.replace( '-', '_' )
            args[ arg_name_ ] = arg
        return selfclass( **args )


class InvocationProcessor( __.enum.Enum ): # TODO: Python 3.11: StrEnum
    ''' Which side executes an invocation. '''

    Application = 'application'
    Provider = 'provider'


InvocationCorrelationId: __.typx.TypeAlias = str


class InvocationSupplement(
    __.immut.DataclassObject
):
    ''' Opaque provider-originated payload for same-provider replay. '''

    payload: __.cabc.Mapping[ str, __.typx.Any ] = (
        __.dcls.field(
            default_factory = lambda: __.types.MappingProxyType( { } ) ) )

    @classmethod
    def from_mapping(
        selfclass,
        mapping: __.cabc.Mapping[ str, __.typx.Any ],
    ) -> __.typx.Self:
        ''' Produces opaque supplement from mapping.

            Per invocation-data-contract: the supplement is opaque to the
            application and must not alias nested mutable data from the
            caller's envelope. The top-level payload is exposed as a
            MappingProxyType (read-only); nested mutable values are
            detached via a bounded ``copy.deepcopy`` so the converser can
            not accidentally observe later mutations of the source
            envelope (e.g., provider response objects that continue to
            accumulate streaming deltas). The external shallow interface
            is preserved: callers still see ``payload`` as a single-layer
            read-only mapping. '''
        from copy import deepcopy
        detached = deepcopy( dict( mapping ) )
        return selfclass(
            payload = __.types.MappingProxyType( detached ) )


class InvocationRequest(
    __.immut.DataclassObject
):
    ''' Provider-neutral invocation (tool use) request. '''

    name: str
    arguments: __.cabc.Mapping[ str, __.typx.Any ]
    invocation: __.typx.Callable # TODO: Full signature.
    correlation_id: InvocationCorrelationId
    processor: InvocationProcessor = InvocationProcessor.Application
    supplement: InvocationSupplement = (
        __.dcls.field( default_factory = InvocationSupplement ) )
    specifics: __.accret.Dictionary = (
        __.dcls.field( default_factory = __.accret.Dictionary ) )

    @classmethod
    def from_descriptor(
        selfclass,
        descriptor: InvocationDescriptor,
        context, # TODO: Signature.
    ) -> __.typx.Self:
        ''' Produces instance from descriptor dictionary. '''
        from . import exceptions as _exceptions
        if not isinstance( descriptor, __.cabc.Mapping ):
            raise _exceptions.InvocationFieldTypeMismatch(
                field = 'descriptor',
                expected_type = 'Mapping',
                received_type = type( descriptor ).__qualname__ )
        if 'name' not in descriptor:
            raise _exceptions.InvocationFieldAbsence( field = 'name' )
        name = descriptor[ 'name' ]
        # Resolve processor before invoker bind so Provider descriptors never
        # enter local Application execution via a name collision.
        if 'processor' in descriptor:
            processor = _processor_from_descriptor( descriptor )
            if InvocationProcessor.Provider is processor:
                raise _exceptions.ProviderInvocationLocalExecution(
                    name = name )
        if name not in context.invokers:
            raise _exceptions.InvocableInaccessibility( name = name )
        invoker = context.invokers[ name ]
        arguments = descriptor.get( 'arguments', { } )
        correlation_id = _correlation_id_from_descriptor( descriptor )
        processor = _processor_from_descriptor( descriptor, invoker = invoker )
        if InvocationProcessor.Provider is processor:
            raise _exceptions.ProviderInvocationLocalExecution( name = name )
        supplement = _supplement_from_descriptor( descriptor )
        # TODO: Provide supplements based on specification from invocable.
        invocation = __.funct.partial(
            invoker,
            auxdata = context.auxdata,
            arguments = arguments,
            supplements = context.supplements,
            correlation_id = correlation_id )
        return selfclass(
            name = name,
            arguments = arguments,
            invocation = invocation,
            correlation_id = correlation_id,
            processor = processor,
            supplement = supplement )


class InvocationResult(
    __.immut.DataclassObject
):
    ''' Provider-neutral invocation (tool use) result. '''

    name: str
    correlation_id: InvocationCorrelationId
    content: __.typx.Any
    processor: InvocationProcessor = InvocationProcessor.Application
    supplement: InvocationSupplement = (
        __.dcls.field( default_factory = InvocationSupplement ) )


class ModelIntegrationBehaviors( __.enum.IntFlag ):
    ''' How to fold attributes from model integrators together. '''
    # TODO: Immutable class attributes.

    Default             = 0
    ReplaceControls     = __.enum.auto( )


class ModelsIntegrator(
    __.immut.DataclassObject
):
    ''' Integrates attributes from configuration for matching models. '''
    # TODO: Immutable class attributes.

    attributes: __.cabc.Mapping[ str, __.typx.Any ]
    behaviors: ModelIntegrationBehaviors
    regex: __.re.Pattern[ str ]

    @classmethod
    def from_descriptor(
        selfclass, descriptor: __.cabc.Mapping[ str, __.typx.Any ]
    ) -> __.typx.Self:
        ''' Instance from configuration. '''
        desc = dict( descriptor )
        # TODO: Error if 'name-regex' is missing.
        regex = __.re.compile( desc.pop( 'name-regex' ) )
        behaviors = ModelIntegrationBehaviors.Default
        if desc.pop( 'replaces-controls', False ):
            behaviors |= ModelIntegrationBehaviors.ReplaceControls
        attributes = __.types.MappingProxyType( desc )
        return selfclass(
            attributes = attributes, behaviors = behaviors, regex = regex )

    def __call__(
        self, name: str, attributes: __.cabc.Mapping[ str, __.typx.Any ]
    ) -> __.cabc.Mapping[ str, __.typx.Any ]:
        ''' Returns integrated copy of model attributes. '''
        if not self.regex.match( name ): return attributes
        ours = dict( self.attributes )
        theirs = dict( attributes )
        controls = ours.pop( 'controls', [ ] )
        if (    'controls' not in theirs
            or  self.behaviors & ModelIntegrationBehaviors.ReplaceControls
        ): theirs[ 'controls' ] = controls
        else: theirs[ 'controls' ].extend( controls )
        _merge_dictionaries_recursive( theirs, ours )
        return __.types.MappingProxyType( theirs )


class ModelGenera( __.enum.Enum ): # TODO: Python 3.11: StrEnum
    ''' Available genera for models. '''

    # Note: Not including domain-specific classifiers or text completers
    #       unless there is a compelling reason.
    AudioGenerator =    'audiogenerator'
    AudioTts =          'audiotts'
    Converser =         'converser'
    PictureGenerator =  'picturegenerator'
    Vectorizer =        'vectorizer'
    VideoGenerator =    'videogenerator'


# TODO: Python 3.12: Use type statement for aliases.
InvocationsRequests: __.typx.TypeAlias = (
    __.cabc.Sequence[ InvocationRequest ] )
ModelsIntegrators: __.typx.TypeAlias = __.cabc.Sequence[ ModelsIntegrator ]
ModelsIntegratorsMutable: __.typx.TypeAlias = (
    __.cabc.MutableSequence[ ModelsIntegrator ] )
ModelsIntegratorsByGenus: __.typx.TypeAlias = (
    __.cabc.Mapping[ ModelGenera, ModelsIntegrators ] )
ModelsIntegratorsByGenusMutable: __.typx.TypeAlias = (
    __.cabc.MutableMapping[ ModelGenera, ModelsIntegratorsMutable ] )


conversation_reactors_minimal = ConversationReactors( )


def create_response_indices( ) -> ResponseIndices:
    ''' Creates accretive response indices. '''
    return ResponseIndices(
        canisters = __.accret.Dictionary( ),
        records = __.accret.Dictionary( ),
        references = __.accret.Dictionary( ) )


def produce_invocation_correlation_id( ) -> InvocationCorrelationId:
    ''' Mints a harness-owned UUID4 correlation identifier. '''
    return __.uuid4( ).hex


def _correlation_id_from_descriptor(
    descriptor: InvocationDescriptor,
) -> InvocationCorrelationId:
    ''' Reuses a present canonical UUID4 hex id; mints only when absent. '''
    from uuid import UUID
    from . import exceptions as _exceptions
    if 'correlation_id' not in descriptor:
        return produce_invocation_correlation_id( )
    raw = descriptor[ 'correlation_id' ]
    if not isinstance( raw, str ):
        raise _exceptions.InvocationCorrelationIdInvalidity( value = raw )
    try: parsed = UUID( hex = raw )
    except ( TypeError, ValueError ) as exception:
        raise _exceptions.InvocationCorrelationIdInvalidity(
            value = raw ) from exception
    if (
            _CORRELATION_ID_UUID_VERSION != parsed.version
        or  parsed.hex != raw
    ):
        raise _exceptions.InvocationCorrelationIdInvalidity( value = raw )
    return raw


def _merge_dictionaries_recursive(
    theirs: __.cabc.MutableMapping[ str, __.typx.Any ],
    ours: __.cabc.Mapping[ str, __.typx.Any ],
):
    for name, our_value in ours.items( ):
        if name not in theirs:
            theirs[ name ] = our_value
            continue
        their_value = theirs[ name ]
        if (    not isinstance( their_value, __.cabc.MutableMapping )
            or  not isinstance( our_value, __.cabc.Mapping )
        ):
            theirs[ name ] = our_value
            continue
        _merge_dictionaries_recursive( their_value, our_value )


def _processor_from_descriptor(
    descriptor: InvocationDescriptor,
    invoker: __.typx.Any = None,
) -> InvocationProcessor:
    from . import exceptions as _exceptions
    if 'processor' in descriptor:
        raw = descriptor[ 'processor' ]
    elif None is not invoker and hasattr( invoker, 'processor' ):
        raw = invoker.processor
    else:
        return InvocationProcessor.Application
    if isinstance( raw, InvocationProcessor ): return raw
    try: return InvocationProcessor( raw )
    except ValueError as exception:
        raise _exceptions.InvocationProcessorInvalidity(
            value = raw ) from exception


def _supplement_from_descriptor(
    descriptor: InvocationDescriptor,
) -> InvocationSupplement:
    raw = descriptor.get( 'supplement' )
    if None is raw: return InvocationSupplement( )
    if isinstance( raw, InvocationSupplement ): return raw
    if isinstance( raw, __.cabc.Mapping ):
        return InvocationSupplement.from_mapping( raw )
    from . import exceptions as _exceptions
    raise _exceptions.InvocationFieldTypeMismatch(
        field = 'supplement',
        expected_type = 'Mapping or InvocationSupplement',
        received_type = type( raw ).__qualname__ )
