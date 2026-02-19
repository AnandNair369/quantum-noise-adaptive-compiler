from nar.backends.qiskit_io import load_qasm, qiskit_to_ir
from nar.noise.models import NoiseModel
from nar.noise.scoring import ScoreConfig, objective
from nar.passes.pipeline import run_pipeline, PipelineConfig

def test_smoke_pipeline_scores():
    qc = load_qasm("examples/bv_4.qasm")
    ir = qiskit_to_ir(qc.remove_final_measurements(inplace=False))
    ir2 = run_pipeline(ir, PipelineConfig(rounds=2))
    s = objective(ir2, NoiseModel(), ScoreConfig())
    assert isinstance(s, float)
