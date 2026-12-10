''' Debug tracing through the dispatcher prepared by Appcore. '''


import builtins as _builtins

import ictr as _ictr

from . import imports as _imports


@_imports.dcls.dataclass
class _TraceState:
    dispatcher: _ictr.Dispatcher | None = None


_state = _TraceState( )


def configure_traces(
    control: _imports.Absential[ _imports.appcore.InscriptionControl ],
) -> None:
    ''' Selects the dispatcher installed by application preparation. '''
    if _imports.is_absent( control ):
        control = _imports.appcore.InscriptionControl( )
    if (
        control.mode is _imports.appcore.ScribePresentations.Null
        or control.install_ictr is False
    ):
        _state.dispatcher = None
        return
    alias = control.ictr_alias
    if _imports.is_absent( alias ): alias = _ictr.builtins_alias_default
    dispatcher = getattr( _builtins, alias, None )
    _state.dispatcher = (
        dispatcher if isinstance( dispatcher, _ictr.Dispatcher ) else None )


def trace( address: str, summary: str, /, *details: object ) -> None:
    ''' Emits an opt-in trace with the originating module's address. '''
    dispatcher = _state.dispatcher
    if dispatcher is None: return
    reporter = dispatcher( 0, address = address )
    if reporter.active:
        reporter( summary, *( repr( detail ) for detail in details ) )
