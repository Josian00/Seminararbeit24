import cv2
import numpy as np


def string_to_binary(message):
    """Konvertiere eine Nachricht in eine binäre Darstellung."""
    if isinstance(message, str):
        message = message.encode()
    return ''.join(f"{byte:08b}" for byte in message)

def hide_data_in_image(image_path, message, output_path):
    """Versteckt eine Nachricht im LSB jedes Pixels eines Bildes."""
    # Bild laden und sicherstellen, dass es im Farbmodus ist
    img = cv2.imread(image_path)
    if img is None:
        raise ValueError("Das Bild konnte nicht geladen werden. Überprüfen Sie den Pfad.")

    # Nachricht zu Binär konvertieren und Stoppsignal hinzufügen
    binary_message = string_to_binary(message) + '00000000'  # 8 Null-Bits als Stoppsignal
    binary_index = 0

    # Nachrichtenbits in das Bild einfügen
    for i in range(img.shape[0]):  # Gehe durch die Zeilen
        for j in range(img.shape[1]):  # Gehe durch die Spalten
            if binary_index < len(binary_message):  # Überprüfe ob noch Nachricht übrig ist
                pixel = img[i, j]  # Hol dir den aktuellen Pixel (B, G, R)
                for k in range(3):  # Durchlaufe jeden Farbkanal
                    if binary_index < len(binary_message):
                        # Setze das LSB von jedem Farbkanal auf das entsprechende Bit der Nachricht
                        img[i, j][k] = (pixel[k] & ~8) | (int(binary_message[binary_index]) << 3)
                        binary_index += 1
                    else:
                        break
            else:
                # Sobald die gesamte Nachricht eingefügt ist, beende die Schleifen
                break
        else:
            continue
        break

    # Speichere das modifizierte Bild
    cv2.imwrite(output_path, img)


def hide_data_in_image_fast(image_path, binary_message, output_path):
    # Load the image
    img = cv2.imread(image_path)
    cv2.imwrite('test.png', img)
    if img is None:
        raise ValueError("Image could not be loaded. Check the path.")

    # Multiply Message to fill the image
    for i in range(0, 1000):
        if len(binary_message) < 4500000:
            binary_message += binary_message
        else:
            break
    binary_message = binary_message[:4500000]
    # Convert the binary message to a NumPy array of integers
    bit_array = np.array([int(bit) for bit in string_to_binary(binary_message)], dtype=np.uint8)

    # Determine how many pixels are needed
    num_bits = len(bit_array)  # Total number of bits in the message
    needed_pixels = int(np.ceil(num_bits / 3.0))  # Each pixel can store 3 bits
    needed_rows = needed_pixels // img.shape[1]
    needed_cols = needed_pixels % img.shape[1]

    # Calculate total bits that fit into the calculated rows and columns
    total_bits = (needed_rows * img.shape[1] * 3) + (needed_cols * 3)
    # Pad the bit array to match this total number of bits
    bit_array = np.pad(bit_array, (0, total_bits - num_bits), 'constant', constant_values=0)

    # Reshape the bit array to fit the dimensions needed
    reshaped_bits = np.zeros((needed_rows + 1 if needed_cols else needed_rows, img.shape[1], 3), dtype=np.uint8)
    reshaped_bits.ravel()[:total_bits] = bit_array << 7  # Shift bits to the third position

    # Clear the third least significant bit in the image where data will be embedded
    img[:needed_rows + 1 if needed_cols else needed_rows, :, :] &= np.uint(~128)

    # Embed the data
    img[:needed_rows + 1 if needed_cols else needed_rows, :, :] |= reshaped_bits

    # Save the modified image
    cv2.imwrite(output_path, img)
    cv2.imwrite('./output.jpg', img)



def binary_to_string(binary_data):
    """Konvertiere eine binäre Sequenz zurück in eine Zeichenkette."""
    characters = []
    for i in range(0, len(binary_data), 8):
        byte = binary_data[i:i+8]
        if byte == '00000000':  # Stoppsignal erkennen
            break
        characters.append(chr(int(byte, 2)))
    return ''.join(characters)

def extract_data_from_image(output_path):
    """Extrahiere die versteckte Nachricht aus dem LSB jedes Pixels eines Bildes."""
    # Bild laden
    img = cv2.imread(output_path)
    if img is None:
        raise ValueError("Das Bild konnte nicht geladen werden. Überprüfen Sie den Pfad.")

    binary_data = ''
    for i in range(img.shape[0]):
        for j in range(img.shape[1]):
            pixel = img[i, j]  # Hole den aktuellen Pixel (B, G, R)
            for k in range(3):  # Durchlaufe jeden Farbkanal
                binary_data += str((pixel[k] & 8) >> 3)  # Füge das LSB des Farbkanals zu den Daten hinzu

    return binary_to_string(binary_data)


def extract_data_from_image_fast(output_path):
    """Extract the hidden message from the third LSB of each pixel in an image."""
    # Load the image
    img = cv2.imread(output_path)
    if img is None:
        raise ValueError("Image could not be loaded. Check the path.")

    # Extract the third LSB from each channel using bitwise operations
    extracted_bits = (img & 128) >> 7  # img & 8 isolates the third LSB, shift it to the LSB place

    # Convert the 3D array to a 1D array of bits
    flat_bits = extracted_bits.ravel()

    # Convert array of bits to a binary string
    binary_data = ''.join(map(str, flat_bits))

    # Convert binary string to characters
    return binary_to_string(binary_data)



# Beispielaufruf der Funktion
message = np.random.bytes(4000000)
message1 = '''Lorem ipsum dolor sit amet, consetetur sadipscing elitr, sed diam nonumy eirmod tempor invidunt ut labore et dolore magna aliquyam erat, sed diam voluptua. At vero eos et accusam et justo duo dolores et ea rebum. Stet clita kasd gubergren, no sea takimata sanctus est Lorem ipsum dolor sit amet. Lorem ipsum dolor sit amet, consetetur sadipscing elitr, sed diam nonumy eirmod tempor invidunt ut labore et dolore magna aliquyam erat, sed diam voluptua. At vero eos et accusam et justo duo dolores et ea rebum. Stet clita kasd gubergren, no sea takimata sanctus est Lorem ipsum dolor sit amet. Lorem ipsum dolor sit amet, consetetur sadipscing elitr, sed diam nonumy eirmod tempor invidunt ut labore et dolore magna aliquyam erat, sed diam voluptua. At vero eos et accusam et justo duo dolores et ea rebum. Stet clita kasd gubergren, no sea takimata sanctus est Lorem ipsum dolor sit amet.Duis autem vel eum iriure dolor in hendrerit in vulputate velit esse molestie consequat, vel illum dolore eu feugiat nulla facilisis at vero eros et accumsan et iusto odio dignissim qui blandit praesent luptatum zzril delenit augue duis dolore te feugait nulla facilisi. Lorem ipsum dolor sit amet, consectetuer adipiscing elit, sed diam nonummy nibh euismod tincidunt ut laoreet dolore magna aliquam erat volutpat.Ut wisi enim ad minim veniam, quis nostrud exerci tation ullamcorper suscipit lobortis nisl ut aliquip ex ea commodo consequat. Duis autem vel eum iriure dolor in hendrerit in vulputate velit esse molestie consequat, vel illum dolore eu feugiat nulla facilisis at vero eros et accumsan et iusto odio dignissim qui blandit praesent luptatum zzril delenit augue duis dolore te feugait nulla facilisi. Nam liber tempor cum soluta nobis eleifend option congue nihil imperdiet doming id quod mazim placerat facer possim assum. Lorem ipsum dolor sit amet, consectetuer adipiscing elit, sed diam nonummy nibh euismod tincidunt ut laoreet dolore magna aliquam erat volutpat. Ut wisi enim ad minim veniam, quis nostrud exerci tation ullamcorper suscipit lobortis nisl ut aliquip ex ea commodo consequat. Duis autem vel eum iriure dolor in hendrerit in vulputate velit esse molestie consequat, vel illum dolore eu feugiat nulla facilisis. At vero eos et accusam et justo duo dolores et ea rebum. Stet clita kasd gubergren, no sea takimata sanctus est Lorem ipsum dolor sit amet.'''
hide_data_in_image_fast('./test.png', message1, './output.png')

# Beispielaufruf der Funktion
extracted_message = extract_data_from_image_fast('./output.jpg')
print(extracted_message)