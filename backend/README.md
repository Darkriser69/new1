# Forensic Extractor Backend

This backend contains a forensic tool for extracting artifacts from disk images.

## Setup

1.  **Create a virtual environment:**
    ```bash
    python3 -m venv venv
    ```

2.  **Activate the virtual environment:**
    ```bash
    source venv/bin/activate
    ```

3.  **Install the dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

4.  **Generate the test image:**
    The `setup_fake_image.sh` script creates a fake forensic disk image for testing purposes.
    **Note:** This script uses `sudo` and will ask for your password.
    ```bash
    ./setup_fake_image.sh
    ```

## Usage

To run the forensic extractor, use the following command:

```bash
python3 forensic_extractor_v3.py --image fake_forensic_image.dd --output output --case-id test_case
```

This will create an `output` directory containing the extracted artifacts.
