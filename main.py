import typing, csv, re
import numpy as np
import pandas as pd

""" Indicies to IPA mapping
"""
frameIndex = [ "a", "ɑ", "æ", "e", "ɛ", "i", "u", "y" ];


"""
    Return the n from "voweln[abc].ogg"
"""
def getVowelIndex(fname:str) -> int:
    return int(re.search(r'vowel(\d)[abc]\.ogg', fname).group(1));

def renamePD(df:pd.DataFrame) -> pd.DataFrame:
    new_columns = dict();
    new_rows = dict();
    for i in range(0, 8):
        new_columns[i] = frameIndex[i];
        new_rows[i] = frameIndex[i];
    print(new_columns, new_rows);
    return df.rename(columns=new_columns, index=new_rows);

if __name__ == "__main__":
    dissim = [
          [ [], [], [], [], [], [], [], [] ],
          [ [], [], [], [], [], [], [], [] ],
          [ [], [], [], [], [], [], [], [] ],
          [ [], [], [], [], [], [], [], [] ],
          [ [], [], [], [], [], [], [], [] ],
          [ [], [], [], [], [], [], [], [] ],
          [ [], [], [], [], [], [], [], [] ],
          [ [], [], [], [], [], [], [], [] ]];
    scores = [
             [ [], [], [], [], [], [], [], [] ],
             [ [], [], [], [], [], [], [], [] ],
             [ [], [], [], [], [], [], [], [] ],
             [ [], [], [], [], [], [], [], [] ],
             [ [], [], [], [], [], [], [], [] ],
             [ [], [], [], [], [], [], [], [] ],
             [ [], [], [], [], [], [], [], [] ],
             [ [], [], [], [], [], [], [], [] ]];

    with open("data-final.csv", newline='') as f:
        entries = list(csv.DictReader(f, delimiter=','));

    kept_trials = 576;
    for i in range(0, len(entries)):
        """ Only consider responses during a (non-practice) trial
        """
        if entries[i]["Display"] == "Trial" and entries[i]["Response Type"] == "response":
            """ Extract the vowel index from the csv for this trial
            """
            vowel_x = getVowelIndex(entries[i]["Spreadsheet: Sound1"]);
            vowel_y = getVowelIndex(entries[i]["Spreadsheet: Sound2"]);

            """ Calculate response time as the difference between
                the onset time of the previous event and the onset
                time of the current event.
            """
            response_time = -1.0;
            previous_onset = float(entries[i-1]["Onset Time"]);
            current_onset = float(entries[i]["Onset Time"]);
            response_time = current_onset - previous_onset;

            """ Calculate the score for this trial, to be added to the
            perceptual matrix. A successful A/X response is +1,
            an incorrect A/X response is -1. A voided response is 0;
            """
            correct_response = entries[i]["Spreadsheet: Type"];
            entered_response = entries[i]["Response"];
            score = 0;
            """ Void all responses recorded before the
                second audio clip began to play.
            """
            if entries[i-1]["Object Name"] != "Audio 2":
                kept_trials -= 1;
                print(f"Discarded: {vowel_x} x {vowel_y}");
            else:
                """ Sum responses
                """
                if entered_response == "Different":
                    resp = 1; # different is 1
                else: resp = 0; # same is 0

                """ Calculate correctness score
                """
                if entered_response != correct_response:
                    score = -1;
                else: score = 1;

            scores[vowel_x][vowel_y].append(score);
            dissim[vowel_x][vowel_y].append(resp);

    prof_matrix = np.zeros((8,8));
    dissim_matrix = np.zeros((8,8));
    dissim_matrix_sym = np.zeros((8,8));
    for x in range(0, 8):
        for y in range(0, 8):
            """ Add dissimilarity score
            """
            summed_resp = np.sum(dissim[x][y]);
            # Make symmetric
            dissim_matrix[x][y] = summed_resp;
            dissim_matrix_sym[x][y] += summed_resp;
            dissim_matrix_sym[y][x] += summed_resp;
            """ Min-max scaling proficiency (scores)
            """
            summed_scores = float(np.sum(scores[x][y]));
            min = len(scores[x][y]) * -1.0;
            max = len(scores[x][y]) * 1.0;
            minmax_result = (summed_scores - min) / (max - min);
            prof_matrix[x][y] = minmax_result;

    print(prof_matrix);
    print(dissim_matrix);
    print(dissim_matrix_sym);
    """ Make the dissim_matrix symmetric
    """

    renamePD(pd.DataFrame(prof_matrix)).to_csv("prof-data.csv")
    renamePD(pd.DataFrame(dissim_matrix_sym)).to_csv("dissim-data.csv")
