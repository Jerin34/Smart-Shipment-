from app.utils.tracking import generate_tracking_number


def test_tracking_number_prefix():

    tracking_number = generate_tracking_number()

    assert isinstance(tracking_number, str)

    assert tracking_number.startswith("SHP-")


def test_tracking_number_uniqueness():

    tracking_numbers = {
        generate_tracking_number()
        for _ in range(1000)
    }

    assert len(tracking_numbers) == 1000