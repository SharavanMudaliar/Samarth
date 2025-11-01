import qa_engine, data_loader
spice, rice, maize = data_loader.load_datasets()
def test_highest_rice():
    result, _ = qa_engine.full_qa("highest rice", spice, rice, maize)
    assert "produced most rice" in result
