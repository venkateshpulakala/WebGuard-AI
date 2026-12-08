import dns.resolver


def get_dns_records(domain):

    record_types = ["A", "AAAA", "MX", "NS", "CNAME", "TXT"]

    results = {}

    for record_type in record_types:

        try:

            answers = dns.resolver.resolve(
                domain,
                record_type,
                lifetime=5
            )

            results[record_type] = []

            for answer in answers:

                results[record_type].append(str(answer))

        except dns.resolver.NoAnswer:

            results[record_type] = []

        except dns.resolver.NXDOMAIN:

            print("Domain does not exist.")
            return {}

        except dns.resolver.NoNameservers:

            results[record_type] = []

        except dns.exception.Timeout:

            results[record_type] = []

        except dns.exception.DNSException:

            results[record_type] = []

    return results


def print_dns_results(results):

    print("\n========== DNS INFORMATION ==========\n")

    for record_type, records in results.items():

        print(f"\n{record_type} Records:")

        if records:

            for record in records:
                print("  ", record)

        else:

            print("  No records found.")

    print("\n======================================")


if __name__ == "__main__":

    domain = input("Enter domain name: ")

    results = get_dns_records(domain)

    if results:
        print_dns_results(results)