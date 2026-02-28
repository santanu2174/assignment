import os
import argparse
import time
import logging
import concurrent.futures
import fitz  # PyMuPDF

logging.basicConfig(
    level = logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    datefmt = "%H:%M:%S"
)
logger = logging.getLogger(__name__)

def compress_pdf_file(file_path, output_dir):
    try:
        filename = os.path.basename(file_path)
        output_path = os.path.join(output_dir,filename)

        initial_size = os.path.getsize(file_path)

        doc = fitz.open(file_path)
        doc.save(output_path, garbage=4, deflate=True)
        doc.close()

        final_size = os.path.getsize(output_path)

        ratio = 0

        if initial_size > 0:
            ratio = (1- (final_size/initial_size)) *100

        return (f"Success: {filename} | Actual Size: {initial_size:.2f} Kb => "
                f"Compressed: {final_size:.2f} Kb | Ratio: {ratio:.2f}% ....")
    except Exception as e:
        return f"Error occurred: {e}"

def process_file(input_dir,output_dir,max_workers=None):
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    pdf_files = [
        os.path.join(input_dir, f)
        for f in os.listdir(input_dir)
        if f.lower().endswith('.pdf')
    ]

    if not pdf_files:
        logger.warning(f"Pdf file not Found in {input_dir}")
        return

    logger.info(f"Starting compression for {len(pdf_files)} files with {max_workers or 'default'} workers...")

    start_time = time.time()

    with concurrent.futures.ProcessPoolExecutor(max_workers=max_workers) as executor:
        future_to_file = {
            executor.submit(compress_pdf_file,pdf,output_dir):pdf
            for pdf in pdf_files
        }

        for future in concurrent.futures.as_completed(future_to_file):
            filepath = future_to_file[future]
            try:
                result = future.result()
                logger.info(result)
            except Exception as e:
                logger.error(f"Generated an exception for {filepath}: {e}")

    end_time = time.time()
    logger.info(f"Processing complete in {end_time - start_time:.2f} seconds.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Concurrent Document Optimizer")
    parser.add_argument("input_dir", help="Directory containing PDF files to compress")
    parser.add_argument("output_dir", help="Directory to save compressed PDF files")
    parser.add_argument("--workers", type=int, default=os.cpu_count(), help="Number of worker processes (default: all available cores)")
    
    args = parser.parse_args()
    
    if not os.path.isdir(args.input_dir):
        logger.error(f"Input directory does not exist: {args.input_dir}")
    else:
        process_file(args.input_dir, args.output_dir, args.workers)