import csv
import statistics


def compute_stats_from_csv(filename='data.csv'):
    try:
        with open(filename, newline='') as f:
            reader = csv.reader(f)
            try:
                headers = next(reader)
            except StopIteration:
                print(f"No data in {filename}")
                return

            # Prepare container for numeric values per column
            cols = {h: [] for h in headers}

            for row in reader:
                for i, h in enumerate(headers):
                    val = row[i].strip() if i < len(row) else ''
                    if val == '':
                        continue
                    try:
                        num = float(val)
                    except ValueError:
                        continue
                    cols[h].append(num)

            for h in headers:
                nums = cols[h]
                if not nums:
                    print(f"{h}: No numeric data")
                    continue
                mean = statistics.mean(nums)
                median = statistics.median(nums)
                stdev = statistics.stdev(nums) if len(nums) > 1 else 0.0

                print(f"{h}:")
                print(f"  Mean: {mean}")
                print(f"  Median: {median}")
                print(f"  Std Dev: {stdev}")
    except FileNotFoundError:
        print(f"File not found: {filename}")
        return


if __name__ == '__main__':
    compute_stats_from_csv()
