''' Debug tracing follows the application inscription control. '''


import builtins
from io import StringIO

import appcore
import ictr
import pytest

from sources.aiwb.__.traces import configure_traces, trace


@pytest.mark.parametrize(
    ('mode', 'install', 'level', 'emits'),
    (
        (appcore.ScribePresentations.Plain, True, -1, False),
        (appcore.ScribePresentations.Plain, True, 0, True),
        (appcore.ScribePresentations.Rich, True, 0, True),
        (appcore.ScribePresentations.Null, True, 0, False),
        (appcore.ScribePresentations.Plain, False, 0, False),
    ),
)
def test_001_trace_respects_inscription(
    monkeypatch: pytest.MonkeyPatch,
    mode: appcore.ScribePresentations,
    install: bool,
    level: int,
    emits: bool,
) -> None:
    ''' Uses the configured alias and skips disabled or silent traces. '''
    target = StringIO( )
    printer = ictr.produce_printer_factory_default( target, colorize = False )
    dispatcher = ictr.produce_dispatcher(
        trace_levels = { None: level }, printer_factories = ( printer, ) )
    alias = 'aiwb_test_trace'
    monkeypatch.setattr( builtins, alias, dispatcher, raising = False )
    control = appcore.InscriptionControl(
        mode = mode, ictr_alias = alias, install_ictr = install )
    try:
        configure_traces( control )
        trace( __name__, 'Trace probe.', 42 )
        output = target.getvalue( )
        if emits:
            assert 'Trace probe.' in output
            assert '42' in output
        else: assert not output
    finally:
        configure_traces( appcore.InscriptionControl( install_ictr = False ) )
